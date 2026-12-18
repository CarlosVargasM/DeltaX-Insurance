package com.deltax.translator
import android.app.Activity
import android.os.Bundle
import android.Manifest
import android.content.pm.PackageManager
import android.widget.*
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.View
import android.view.ViewGroup

class MainActivity : Activity() {
    private lateinit var speech: LocalSpeech
    private lateinit var translation: LocalTranslation
    private lateinit var status: TextView
    private lateinit var voices: Spinner
    private lateinit var direction: Spinner
    private lateinit var transcript: TextView
    private lateinit var meetingAudio: MeetingAudio
    private var ready = false
    private var active = false
    private fun color(hex: String) = Color.parseColor(hex)
    private fun styleButton(button: Button) {
        button.backgroundTintList = null
        button.background = GradientDrawable().apply { colors = intArrayOf(color("#294B32"), color("#426B46"), color("#31583B")); orientation = GradientDrawable.Orientation.TL_BR; setStroke(1, color("#A9B8A5")); cornerRadius = 14f * resources.displayMetrics.density }
        button.setTextColor(Color.WHITE)
        button.minHeight = (48 * resources.displayMetrics.density).toInt()
    }
    private fun adapter(items: List<String>) = object : ArrayAdapter<String>(this, android.R.layout.simple_spinner_dropdown_item, items) {
        override fun getView(position: Int, convertView: View?, parent: ViewGroup): View = super.getView(position, convertView, parent).apply { (this as TextView).setTextColor(color("#25392C")); setBackgroundColor(color("#F1F2E8")) }
        override fun getDropDownView(position: Int, convertView: View?, parent: ViewGroup): View = super.getDropDownView(position, convertView, parent).apply { (this as TextView).setTextColor(color("#25392C")); setBackgroundColor(color("#F1F2E8")) }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        speech = LocalSpeech(this)
        meetingAudio = MeetingAudio(this)
        translation = LocalTranslation()
        val panel = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24,24,24,24); setBackgroundColor(color("#F8F8EE")) }
        setContentView(panel)
        panel.addView(TextView(this).apply { text = "DeltaX Translator"; textSize = 28f; setTextColor(color("#25392C")) })
        var english = false
        val labels = mutableListOf<Pair<TextView,String>>()
        val dictionary = mapOf("Discurso" to "Speech", "Conversación" to "Conversation", "Reunión" to "Meeting", "Iniciar" to "Start", "Detener" to "Stop", "Preparando modelos locales" to "Preparing local models", "Modelos preparados" to "Models ready", "Escuchando" to "Listening", "Detenido" to "Stopped", "Audio de reunión pendiente de integración" to "Meeting audio integration pending", "Modelos o voz no disponibles" to "Models or voice unavailable", "Voz local no disponible" to "Local voice unavailable")
        fun localized(s: String) = if (english) dictionary[s] ?: s else s
        val languageBar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = android.view.Gravity.END }
        panel.addView(languageBar, 0)
        var mode = "Discurso"
        val modeStatus = TextView(this).apply { text = "Discurso"; setTextColor(color("#526354")) }
        for (name in listOf("Discurso", "Conversación", "Reunión")) {
            panel.addView(Button(this).apply {
                text = name
                labels.add(this to name)
                styleButton(this)
                setOnClickListener {
                    active = false
                    speech.stop()
                    meetingAudio.stop()
                    mode = name
                    modeStatus.text = localized(name)
                }
            })
        }
        panel.addView(modeStatus)
        status = TextView(this).apply { text = "Preparando modelos locales"; setTextColor(color("#526354")) }; panel.addView(status)
        direction = Spinner(this); direction.adapter = adapter(listOf("Español → English","English → Español")); panel.addView(direction)
        voices = Spinner(this); panel.addView(voices)
        transcript = TextView(this).apply { setTextColor(color("#25392C")); setBackgroundColor(color("#F1F2E8")); textSize = 18f; setPadding(16,16,16,16) }
        val start = Button(this).apply { text = "Iniciar"; labels.add(this to "Iniciar"); styleButton(this) }; panel.addView(start)
        panel.addView(Button(this).apply { text = "Detener"; labels.add(this to "Detener"); styleButton(this); setOnClickListener { active = false; speech.stop(); meetingAudio.stop(); status.text = localized("Detenido") } })
        panel.addView(ScrollView(this).apply { addView(transcript) })
        for (lang in listOf("ES","EN")) {
            languageBar.addView(Button(this).apply {
                text = lang
                styleButton(this)
                setOnClickListener {
                    english = lang == "EN"
                    labels.forEach { (view, original) -> view.text = localized(original) }
                    val current = status.text.toString()
                    status.text = localized(dictionary.entries.firstOrNull { it.value == current }?.key ?: current)
                    modeStatus.text = localized(mode)
                }
            })
        }
        val welcome = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = android.view.Gravity.CENTER
            setPadding(32,32,32,32)
            setBackgroundColor(color("#F8F8EE"))
        }
        val welcomeBar = LinearLayout(this).apply { gravity = android.view.Gravity.END }
        welcome.addView(welcomeBar)
        welcome.addView(TextView(this).apply { text = "DeltaX"; textSize = 48f; gravity = android.view.Gravity.CENTER; setTextColor(color("#25392C")) })
        welcome.addView(TextView(this).apply { text = "Agtech · Carbon Credits · Green Finance"; gravity = android.view.Gravity.CENTER; setTextColor(color("#526354")) })
        val headline = TextView(this).apply { text = "HABLA.\nCOMUNICA.\nCONECTA."; textSize = 34f; typeface = android.graphics.Typeface.SERIF; gravity = android.view.Gravity.CENTER; setTextColor(color("#25392C")); setPadding(0,64,0,64) }
        welcome.addView(headline)
        val begin = Button(this).apply { text = "Comenzar"; styleButton(this); setOnClickListener { setContentView(panel) } }
        welcome.addView(begin, LinearLayout.LayoutParams(-1,-2))
        for (lang in listOf("ES","EN")) {
            welcomeBar.addView(Button(this).apply {
                text = lang
                styleButton(this)
                setOnClickListener {
                    languageBar.getChildAt(if (lang == "ES") 0 else 1).performClick()
                    headline.text = if (english) "SPEAK.\nCOMMUNICATE.\nCONNECT." else "HABLA.\nCOMUNICA.\nCONECTA."
                    begin.text = if (english) "Begin" else "Comenzar"
                }
            })
        }
        setContentView(welcome)
        fun refreshVoices() { voices.adapter = adapter(speech.voices(if(direction.selectedItemPosition == 0) "en" else "es").toList()) }
        direction.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: android.widget.AdapterView<*>?, v: android.view.View?, position: Int, id: Long) { active = false; speech.stop(); meetingAudio.stop(); refreshVoices() }
            override fun onNothingSelected(p: android.widget.AdapterView<*>?) {}
        }
        speech.initializeVoice { ok -> runOnUiThread { if(ok) refreshVoices() else status.text = localized("Voz local no disponible") } }
        translation.prepare({ ready = true; status.text = localized("Modelos preparados") }, { status.text = it.message })
        start.setOnClickListener {

            if(checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) { requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO),1); return@setOnClickListener }
            if(!ready || voices.selectedItem == null) { status.text = localized("Modelos o voz no disponibles"); return@setOnClickListener }
            if(!speech.selectVoice(voices.selectedItem.toString())) return@setOnClickListener
            val source = if(direction.selectedItemPosition == 0) "es" else "en"
            try {
                if (mode == "Reunión" && !meetingAudio.start()) { status.text = if (english) "Connect a meeting audio device" else "Conecta un dispositivo de audio para reunión"; return@setOnClickListener }
                active = true
                speech.listen(source, { original, detected ->
                    val target = if (mode != "Discurso") (if (detected == "es") "en" else "es") else (if (source == "es") "en" else "es")
                    val deliver: (String) -> Unit = { translated ->
                        if (active) {
                            val selected = voices.selectedItem?.toString()
                            val available = speech.voices(target)
                            val voice = if (selected in available) selected else available.firstOrNull()
                            if (voice != null && speech.selectVoice(voice)) {
                                transcript.append(original+"\n"+translated+"\n\n")
                                speech.speak(translated)
                            } else status.text = localized("Voz local no disponible")
                        }
                    }
                    if (detected == target) deliver(original) else translation.translate(original,detected,deliver,{ status.text = it.message })
                }, { active = false; status.text = "Reconocimiento: "+it })
                status.text = localized("Escuchando")
            } catch(e: Exception) { active = false; status.text = e.message }
        }
    }
    override fun onDestroy() { active = false; meetingAudio.stop(); speech.close(); translation.close(); super.onDestroy() }
}
