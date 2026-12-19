import SwiftUI
import Speech
import AVFoundation
import Translation

enum Language: String, CaseIterable, Identifiable {
    case es, en, qu, na, ht
    var id: String { rawValue }
    var label: String {
        switch self {
        case .es: return "Español"
        case .en: return "English"
        case .qu: return "Runasimi"
        case .na: return "Náhuat"
        case .ht: return "Kreyòl ayisyen"
        }
    }
    var locale: String { self == .es ? "es-ES" : self == .en ? "en-US" : rawValue }
    var implemented: Bool { self == .es || self == .en }
    static func authorized(_ a: Self, _ b: Self) -> Bool {
        a != b && (a.implemented || b.implemented)
    }
    static func available(_ a: Self, _ b: Self) -> Bool {
        authorized(a,b) && a.implemented && b.implemented
    }
}

@MainActor final class VoiceInput: ObservableObject {
    @Published var listening = false
    @Published var status = "Preparado"
    @Published var transcript = ""
    private let engine = AVAudioEngine()
    private let speaker = AVSpeechSynthesizer()
    private var request: SFSpeechAudioBufferRecognitionRequest?
    private var task: SFSpeechRecognitionTask?
    private var installedTap = false
    private var generation = UUID()
    func start(_ language: Language) async {
        cancel()
        let id = generation
        let permission = await withCheckedContinuation { continuation in
            SFSpeechRecognizer.requestAuthorization { value in continuation.resume(returning: value) }
        }
        guard id == generation else { return }
        guard permission == .authorized else { status = "Permiso de reconocimiento denegado"; return }
        let mic = await withCheckedContinuation { continuation in
            AVAudioSession.sharedInstance().requestRecordPermission { value in continuation.resume(returning: value) }
        }
        guard id == generation else { return }
        guard mic else { status = "Permiso de micrófono denegado"; return }
        guard let recognizer = SFSpeechRecognizer(locale: Locale(identifier: language.locale)),
              recognizer.isAvailable, recognizer.supportsOnDeviceRecognition else {
            status = "Reconocimiento local no disponible"; return
        }
        do {
            let session = AVAudioSession.sharedInstance()
            try session.setCategory(.playAndRecord, mode: .default, options: [.defaultToSpeaker, .allowBluetooth])
            try session.setActive(true)
            let input = engine.inputNode
            let format = input.outputFormat(forBus: 0)
            guard format.sampleRate > 0, format.channelCount > 0 else { status = "Micrófono no disponible"; return }
            let capture = SFSpeechAudioBufferRecognitionRequest()
            capture.requiresOnDeviceRecognition = true
            capture.shouldReportPartialResults = true
            request = capture
            transcript = ""
            input.installTap(onBus: 0, bufferSize: 1024, format: format) { buffer, _ in capture.append(buffer) }
            installedTap = true
            task = recognizer.recognitionTask(with: capture) { [weak self] result, error in
                let text = result?.bestTranscription.formattedString
                let final = result?.isFinal ?? false
                let failure = error?.localizedDescription
                Task { @MainActor in
                    guard let self, self.generation == id else { return }
                    if let text { self.transcript = text }
                    if final { self.finish(); self.status = "Texto reconocido" }
                    else if let failure { self.finish(); self.status = failure }
                }
            }
            engine.prepare()
            try engine.start()
            listening = true
            status = "Escuchando"
        } catch { cancel(); status = error.localizedDescription }
    }
    func finish() {
        if engine.isRunning { engine.stop() }
        if installedTap { engine.inputNode.removeTap(onBus: 0); installedTap = false }
        request?.endAudio()
        listening = false
    }
    func cancel() {
        generation = UUID()
        finish()
        task?.cancel()
        task = nil
        request = nil
        speaker.stopSpeaking(at: .immediate)
    }
    func speak(_ text: String, language: Language) {
        guard let voice = AVSpeechSynthesisVoice(language: language.locale) else {
            status = "Voz local no disponible"; return
        }
        do {
            try AVAudioSession.sharedInstance().setCategory(.playback)
            try AVAudioSession.sharedInstance().setActive(true)
            let utterance = AVSpeechUtterance(string: text)
            utterance.voice = voice
            speaker.speak(utterance)
            status = "Traducción disponible"
        } catch { status = error.localizedDescription }
    }
}

struct TranslatorView: View {
    @StateObject private var voice = VoiceInput()
    @State private var source: Language = .es
    @State private var target: Language = .en
    @State private var translated = ""
    @State private var pending = ""
    @State private var config: TranslationSession.Configuration?
    @State private var busy = false
    @State private var english = false
    @State private var generation = UUID()
    private var available: Bool { Language.available(source,target) }
    private func label(_ es: String, _ en: String) -> String { english ? en : es }
    private func reset() {
        generation = UUID()
        voice.cancel()
        config = nil
        translated = ""
        busy = false
        voice.transcript = ""
        voice.status = available ? "Preparado" : "Traducción no disponible por el momento"
    }
    private func translate() {
        guard available, !busy, !voice.transcript.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        voice.cancel()
        pending = voice.transcript
        busy = true
        translated = ""
        generation = UUID()
        if config == nil {
            config = .init(source: Locale.Language(identifier: source.rawValue), target: Locale.Language(identifier: target.rawValue))
        } else { config?.invalidate() }
    }
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                HStack {
                    Image("DeltaXLogo").resizable().scaledToFit().frame(height: 65)
                        .accessibilityLabel("DeltaX")
                    Spacer()
                    Button(english ? "ES" : "EN") { english.toggle() }
                }
                Text("TRANSLATOR").font(.title2.bold())
                HStack {
                    Picker(label("Origen","Source"), selection: $source) {
                        ForEach(Language.allCases) { Text($0.label).tag($0) }
                    }.pickerStyle(.menu)
                    Button { let old = source; source = target; target = old } label: { Image(systemName: "arrow.left.arrow.right") }
                    Picker(label("Destino","Target"), selection: $target) {
                        ForEach(Language.allCases.filter { Language.authorized(source,$0) }) { Text($0.label).tag($0) }
                    }.pickerStyle(.menu)
                }
                if !available {
                    Text(label("Traducción no disponible por el momento","Translation currently unavailable")).foregroundStyle(.orange)
                }
                Text(label("Original","Original")).font(.headline)
                TextEditor(text: $voice.transcript).frame(minHeight: 115).scrollContentBackground(.hidden)
                    .padding(6).background(.white.opacity(0.7)).clipShape(RoundedRectangle(cornerRadius: 10))
                    .disabled(voice.listening || busy)
                HStack {
                    Button(voice.listening ? label("Detener","Stop") : label("Hablar","Speak")) {
                        if voice.listening { voice.finish() }
                        else { Task { await voice.start(source) } }
                    }.buttonStyle(.borderedProminent).disabled(!available || busy)
                    Button(label("Traducir","Translate"), action: translate).buttonStyle(.borderedProminent)
                        .disabled(!available || busy || voice.listening || voice.transcript.isEmpty)
                }
                Text(label("Traducción","Translation")).font(.headline)
                Text(translated.isEmpty ? "—" : translated).font(.title3).textSelection(.enabled)
                Button(label("Escuchar","Listen")) { voice.speak(translated, language: target) }
                    .buttonStyle(.bordered).disabled(translated.isEmpty || voice.listening || busy)
                if busy { ProgressView() }
                Text(voice.status).font(.footnote)
                Spacer()
            }.padding(24)
        }
        .background(Color(red: 0.98, green: 0.976, blue: 0.945))
        .foregroundStyle(Color(red: 0.14, green: 0.22, blue: 0.16))
        .tint(Color(red: 0.14, green: 0.23, blue: 0.18))
        .onChange(of: source) { _, value in
            if !Language.authorized(value,target) { target = value == .es ? .en : .es }
            reset()
        }
        .onChange(of: target) { _, _ in reset() }
        .translationTask(config) { session in
            let id = generation
            let input = pending
            do {
                let response = try await session.translate(input)
                guard id == generation else { return }
                translated = response.targetText
                busy = false
                voice.speak(translated, language: target)
            } catch {
                guard id == generation else { return }
                busy = false
                voice.status = error.localizedDescription
            }
        }
    }
}

@main struct DeltaXTranslatorApp: App {
    var body: some Scene { WindowGroup { TranslatorView() } }
}
