package com.deltax.translator
import android.app.Activity
import android.os.Bundle
import android.Manifest
import android.content.pm.PackageManager
import android.widget.*

class MainActivity : Activity() {
    private lateinit var speech: LocalSpeech
    private lateinit var translation: LocalTranslation
    private lateinit var status: TextView
    private lateinit var voices: Spinner
    private lateinit var direction: Spinner
    private lateinit var transcript: TextView
    private var ready = false
    private var active = false
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        speech = LocalSpeech(this)
        translation = LocalTranslation()
        val panel = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24,24,24,24) }
        setContentView(panel)
        panel.addView(TextView(this).apply { text = "DeltaX Translator"; textSize = 28f })
        status = TextView(this).apply { text = "Preparando modelos locales" }; panel.addView(status)
        direction = Spinner(this); direction.adapter = ArrayAdapter(this,android.R.layout.simple_spinner_dropdown_item,listOf("Español → English","English → Español")); panel.addView(direction)
        voices = Spinner(this); panel.addView(voices)
        transcript = TextView(this)
        val start = Button(this).apply { text = "Iniciar" }; panel.addView(start)
        panel.addView(Button(this).apply { text = "Detener"; setOnClickListener { active = false; speech.stop(); status.text = "Detenido" } })
        panel.addView(ScrollView(this).apply { addView(transcript) })
        fun refreshVoices() { voices.adapter = ArrayAdapter(this,android.R.layout.simple_spinner_dropdown_item,speech.voices(if(direction.selectedItemPosition == 0) "en" else "es")) }
        direction.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: android.widget.AdapterView<*>?, v: android.view.View?, position: Int, id: Long) { active = false; speech.stop(); refreshVoices() }
            override fun onNothingSelected(p: android.widget.AdapterView<*>?) {}
        }
        speech.initializeVoice { ok -> runOnUiThread { if(ok) refreshVoices() else status.text = "Voz local no disponible" } }
        translation.prepare({ ready = true; status.text = "Modelos preparados" }, { status.text = it.message })
        start.setOnClickListener {
            if(checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) { requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO),1); return@setOnClickListener }
            if(!ready || voices.selectedItem == null) { status.text = "Modelos o voz no disponibles"; return@setOnClickListener }
            if(!speech.selectVoice(voices.selectedItem.toString())) return@setOnClickListener
            val source = if(direction.selectedItemPosition == 0) "es" else "en"
            try {
                active = true
                speech.listen(source, { original ->
                    translation.translate(original,source,{ translated -> if(active) { transcript.append(original+"\n"+translated+"\n\n"); speech.speak(translated) } },{ status.text = it.message })
                }, { active = false; status.text = "Reconocimiento: "+it })
                status.text = "Escuchando"
            } catch(e: Exception) { active = false; status.text = e.message }
        }
    }
    override fun onDestroy() { active = false; speech.close(); translation.close(); super.onDestroy() }
}
