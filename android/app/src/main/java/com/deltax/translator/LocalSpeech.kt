package com.deltax.translator

import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.speech.RecognitionSupport
import android.speech.RecognitionSupportCallback
import android.speech.ModelDownloadListener
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import java.util.Locale

class LocalSpeech(private val context: Context) {
    private var recognizer: SpeechRecognizer? = null
    private var tts: TextToSpeech? = null
    private var running = false
    fun initializeVoice(ready: (Boolean) -> Unit) {
        tts = TextToSpeech(context) { status -> ready(status == TextToSpeech.SUCCESS) }
    }
    fun voices(language: String): List<String> =
        tts?.voices?.filter { !it.isNetworkConnectionRequired && it.locale.language == language }
            ?.map { it.name }?.sorted() ?: emptyList()
    fun selectVoice(name: String): Boolean {
        val engine = tts ?: return false
        val voice = engine.voices.firstOrNull { it.name == name && !it.isNetworkConnectionRequired } ?: return false
        return engine.setVoice(voice) == TextToSpeech.SUCCESS
    }
    fun speak(text: String): Int = tts?.speak(text, TextToSpeech.QUEUE_ADD, null, java.util.UUID.randomUUID().toString()) ?: TextToSpeech.ERROR
    fun listen(language: String, result: (String, String) -> Unit, error: (Int) -> Unit) {
        stop()
        if (Build.VERSION.SDK_INT < 31 || !SpeechRecognizer.isOnDeviceRecognitionAvailable(context)) { error(SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE); return }
        val engine = SpeechRecognizer.createOnDeviceSpeechRecognizer(context)
        recognizer = engine
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, if(language == "es") "es-ES" else "en-US")
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
            if (Build.VERSION.SDK_INT >= 34) {
                putExtra(RecognizerIntent.EXTRA_ENABLE_LANGUAGE_DETECTION, true)
                putExtra(RecognizerIntent.EXTRA_ENABLE_LANGUAGE_SWITCH, RecognizerIntent.LANGUAGE_SWITCH_BALANCED)
                putStringArrayListExtra(RecognizerIntent.EXTRA_LANGUAGE_DETECTION_ALLOWED_LANGUAGES, arrayListOf("es-ES", "en-US"))
                putStringArrayListExtra(RecognizerIntent.EXTRA_LANGUAGE_SWITCH_ALLOWED_LANGUAGES, arrayListOf("es-ES", "en-US"))
            }
        }
        var detected = language
        running = true
        engine.setRecognitionListener(object : RecognitionListener {
            override fun onLanguageDetection(results: Bundle) {
                val lang = results.getString(SpeechRecognizer.DETECTED_LANGUAGE)?.substringBefore('-')
                if (lang == "es" || lang == "en") detected = lang
            }
            override fun onResults(bundle: Bundle?) {
                bundle?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()?.let { result(it, detected) }
                if (running) engine.startListening(intent)
            }
            override fun onError(code: Int) {
                if (!running) return
                if (code == SpeechRecognizer.ERROR_NO_MATCH || code == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) engine.startListening(intent)
                else { running = false; error(code) }
            }
            override fun onReadyForSpeech(params: Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(rmsdB: Float) {}
            override fun onBufferReceived(buffer: ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onPartialResults(partialResults: Bundle?) {}
            override fun onEvent(eventType: Int, params: Bundle?) {}
        })
        if (Build.VERSION.SDK_INT >= 33) {
            val required = if (Build.VERSION.SDK_INT >= 34) listOf("es-ES", "en-US") else listOf(if (language == "es") "es-ES" else "en-US")
            fun prepare(index: Int) {
                if (!running || recognizer !== engine) return
                if (index == required.size) { engine.startListening(intent); return }
                val tag = required[index]
                val request = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE, tag)
                    putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                }
                engine.checkRecognitionSupport(request, context.mainExecutor, object : RecognitionSupportCallback {
                    override fun onSupportResult(support: RecognitionSupport) {
                        if (!running || recognizer !== engine) return
                        if (support.installedOnDeviceLanguages.any { it.replace('_','-').equals(tag, true) }) {
                            prepare(index + 1)
                        } else if (Build.VERSION.SDK_INT >= 34) {
                            engine.triggerModelDownload(request, context.mainExecutor, object : ModelDownloadListener {
                                override fun onSuccess() { prepare(index + 1) }
                                override fun onProgress(completedPercent: Int) {}
                                override fun onScheduled() { if (running && recognizer === engine) { running = false; error(SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE) } }
                                override fun onError(code: Int) { if (running && recognizer === engine) { running = false; error(code) } }
                            })
                        } else {
                            engine.triggerModelDownload(request)
                            running = false
                            error(SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE)
                        }
                    }
                    override fun onError(code: Int) {
                        if (running && recognizer === engine) { running = false; error(code) }
                    }
                })
            }
            prepare(0)
        } else engine.startListening(intent)
    }
    fun stop() { running = false; recognizer?.cancel(); recognizer?.destroy(); recognizer = null }
    fun close() { stop(); tts?.shutdown(); tts = null }
}
