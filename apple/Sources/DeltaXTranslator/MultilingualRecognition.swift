import Foundation
import WhisperKit

actor MultilingualRecognition {
    private var engine: WhisperKit?
    func prepare() async throws {
        if engine == nil {
            engine = try await WhisperKit(WhisperKitConfig(model: "openai_whisper-small"))
        }
    }
    func transcribe(samples: [Float]) async throws -> String {
        try await prepare()
        guard let engine else { throw RecognitionError.unavailable }
        let options = DecodingOptions(task: .transcribe, language: nil, detectLanguage: true)
        let results = try await engine.transcribe(audioArray: samples, decodeOptions: options)
        return results.map { $0.text }.joined(separator: " ")
    }
    enum RecognitionError: Error { case unavailable }
}
