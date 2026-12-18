package com.deltax.translator
import com.google.mlkit.nl.translate.Translation
import com.google.mlkit.nl.translate.TranslateLanguage
import com.google.mlkit.nl.translate.TranslatorOptions
import com.google.mlkit.common.model.DownloadConditions

class LocalTranslation : AutoCloseable {
    private val esEn = Translation.getClient(TranslatorOptions.Builder()
        .setSourceLanguage(TranslateLanguage.SPANISH).setTargetLanguage(TranslateLanguage.ENGLISH).build())
    private val enEs = Translation.getClient(TranslatorOptions.Builder()
        .setSourceLanguage(TranslateLanguage.ENGLISH).setTargetLanguage(TranslateLanguage.SPANISH).build())
    fun prepare(ready: () -> Unit, error: (Exception) -> Unit) {
        val conditions = DownloadConditions.Builder().build()
        esEn.downloadModelIfNeeded(conditions).addOnSuccessListener {
            enEs.downloadModelIfNeeded(conditions).addOnSuccessListener { ready() }.addOnFailureListener { error(it) }
        }.addOnFailureListener { error(it) }
    }
    fun translate(text: String, source: String, result: (String) -> Unit, error: (Exception) -> Unit) {
        require(source == "es" || source == "en")
        val engine = if (source == "es") esEn else enEs
        engine.translate(text).addOnSuccessListener { result(it) }.addOnFailureListener { error(it) }
    }
    override fun close() { esEn.close(); enEs.close() }
}
