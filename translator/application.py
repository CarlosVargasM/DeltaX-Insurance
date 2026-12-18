"""Application controller; no UI design assumptions."""
from recognition import Recognition
from echo import PlaybackReference
from translation import Translation
from selected_voice import SelectedVoice
from routing import Routing
from session import Session
from performance import Metrics, MeasuredTranslation, MeasuredVoice, MeasuredRouting

class Application:
    def __init__(self, microphone, meeting_capture, virtual_output,
                 speaker, receive_text, on_error,
                 device="cpu", receive_audio=None, playback_device=None):
        self.metrics = Metrics()
        outgoing = Recognition(language="es", device=device)
        incoming = Recognition(language="en", device=device, model=outgoing.model)
        translation = MeasuredTranslation(Translation(device), self.metrics)
        translation.warmup()
        voice = SelectedVoice(device)
        voice.select(speaker)
        self.voice = voice
        routing = Routing(microphone, meeting_capture, virtual_output, playback_device)
        reference = PlaybackReference()
        outgoing.audio_filter = reference.filter
        def playback(wave, rate):
            reference.push(wave, rate)
            (receive_audio or routing.receive)(wave, rate)
        self.session = Session(outgoing, incoming, translation,
            MeasuredVoice(voice, self.metrics),
            MeasuredRouting(routing, self.metrics).send,
            receive_text, on_error, receive_audio=playback)
        self.microphone = microphone
        self.meeting_capture = meeting_capture

    def start(self):
        self.session.start(self.microphone, self.meeting_capture)

    def stop(self):
        self.session.stop()

    def latency(self):
        return self.metrics.snapshot()
