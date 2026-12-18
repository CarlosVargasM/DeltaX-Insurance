"""Application controller; no UI design assumptions."""
from recognition import Recognition
from translation import Translation
from voice import Voice
from routing import Routing
from session import Session
from performance import Metrics, MeasuredTranslation, MeasuredVoice, MeasuredRouting

class Application:
    def __init__(self, microphone, meeting_capture, virtual_output,
                 reference_audio, reference_text, receive_text, on_error,
                 device="cpu"):
        self.metrics = Metrics()
        outgoing = Recognition(language="es", device=device)
        incoming = Recognition(language="en", device=device)
        translation = MeasuredTranslation(Translation(device), self.metrics)
        translation.warmup()
        voice = Voice(device)
        voice.enroll(reference_audio, reference_text)
        routing = Routing(microphone, meeting_capture, virtual_output)
        self.session = Session(outgoing, incoming, translation,
            MeasuredVoice(voice, self.metrics),
            MeasuredRouting(routing, self.metrics).send,
            receive_text, on_error)
        self.microphone = microphone
        self.meeting_capture = meeting_capture

    def start(self):
        self.session.start(self.microphone, self.meeting_capture)

    def stop(self):
        self.session.stop()

    def latency(self):
        return self.metrics.snapshot()
