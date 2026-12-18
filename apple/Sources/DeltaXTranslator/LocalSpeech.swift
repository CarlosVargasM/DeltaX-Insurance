import Foundation
import Speech
import AVFoundation

final class LocalSpeech: NSObject {
    private let engine = AVAudioEngine()
    private let synthesizer = AVSpeechSynthesizer()
    private var task: SFSpeechRecognitionTask?
    private var request: SFSpeechAudioBufferRecognitionRequest?
    private var tapped = false

    func start(locale: String, result: @escaping (String) -> Void, failure: @escaping (String) -> Void) {
        stop()
        SFSpeechRecognizer.requestAuthorization { status in
            DispatchQueue.main.async {
                guard status == .authorized else { failure("Permiso de reconocimiento requerido"); return }
                guard let recognizer = SFSpeechRecognizer(locale: Locale(identifier: locale)), recognizer.supportsOnDeviceRecognition else { failure("Reconocimiento local no disponible"); return }
                do {
                    #if os(iOS)
                    try AVAudioSession.sharedInstance().setCategory(.playAndRecord, mode: .voiceChat, options: [.defaultToSpeaker, .allowBluetooth])
                    try AVAudioSession.sharedInstance().setActive(true)
                    #endif
                    let req = SFSpeechAudioBufferRecognitionRequest()
                    req.requiresOnDeviceRecognition = true
                    req.shouldReportPartialResults = false
                    self.request = req
                    let input = self.engine.inputNode
                    input.installTap(onBus: 0, bufferSize: 1024, format: input.outputFormat(forBus: 0)) { buffer, _ in req.append(buffer) }
                    self.tapped = true
                    self.task = recognizer.recognitionTask(with: req) { response, error in
                        if let response, response.isFinal { DispatchQueue.main.async { result(response.bestTranscription.formattedString) } }
                        if let error { DispatchQueue.main.async { failure(error.localizedDescription) } }
                    }
                    self.engine.prepare()
                    try self.engine.start()
                } catch { self.stop(); failure(error.localizedDescription) }
            }
        }
    }
    func speak(_ text: String, voice: AVSpeechSynthesisVoice) {
        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = voice
        synthesizer.speak(utterance)
    }
    func voices(language: String) -> [AVSpeechSynthesisVoice] {
        AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix(language) }
    }
    func stop() {
        engine.stop()
        if tapped { engine.inputNode.removeTap(onBus: 0); tapped = false }
        request?.endAudio()
        task?.cancel()
        request = nil
        task = nil
        synthesizer.stopSpeaking(at: .immediate)
    }
}
