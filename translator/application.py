"""Application controller; no UI design assumptions."""
from recognition import Recognition
from echo import PlaybackReference
from translation import Translation
from selected_voice import SelectedVoice
from routing import Routing
import sounddevice as sd
import numpy as np
from scipy.signal import resample_poly
from math import gcd
from session import Session
from performance import Metrics, MeasuredTranslation, MeasuredVoice, MeasuredRouting

class Application:
    def __init__(self, microphone, meeting_capture, virtual_output,
                 speaker, receive_text, on_error,
                 device="cpu", receive_audio=None, playback_device=None, mode='meeting', target_language='en'):
        self.metrics = Metrics()
        outgoing = Recognition(language=None, device=device)
        incoming = Recognition(language=None, device=device, model=outgoing.model)
        translation = MeasuredTranslation(Translation(device), self.metrics)
        translation.warmup()
        voice = SelectedVoice(device)
        voice.select(speaker)
        self.voice = voice
        if mode != 'meeting':
            reference = PlaybackReference()
            outgoing.audio_filter = reference.filter
            def play(wave, rate):
                reference.push(wave, rate)
                info = sd.query_devices(playback_device, 'output')
                native = int(info['default_samplerate'])
                g = gcd(native, int(rate))
                audio = resample_poly(np.asarray(wave, dtype=np.float32).reshape(-1), native//g, int(rate)//g)
                channels = min(2, int(info['max_output_channels']))
                with sd.OutputStream(device=playback_device, samplerate=native, channels=channels, dtype='float32') as stream:
                    stream.write(np.repeat(np.clip(audio,-1,1)[:,None],channels,axis=1).astype(np.float32))
            self.session = Session(outgoing, None, translation, MeasuredVoice(voice, self.metrics), play, receive_text, on_error, target_language='auto' if mode == 'conversation' else target_language)
            self.microphone = microphone
            self.meeting_capture = None
            return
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
