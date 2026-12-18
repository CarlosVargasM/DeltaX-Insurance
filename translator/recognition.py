"""Local microphone capture and automatic speech segmentation."""
import queue
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

class Recognition:
    def __init__(self, language=None, device="cpu", model=None):
        self.language = language
        self.audio_filter = None
        self.model = model or WhisperModel("small", device=device, compute_type="int8")

    def transcribe(self, audio):
        segments, info = self.model.transcribe(
            np.asarray(audio, dtype=np.float32).reshape(-1),
            language=self.language, vad_filter=True,
            multilingual=self.language is None,
            condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segments).strip(), info.language

    def listen(self, input_device=None, stop=None, silence_seconds=0.6, sensitivity=0.008):
        frames = queue.Queue()
        def callback(indata, count, timing, status):
            frames.put(indata[:, 0].copy())
        active = []
        quiet = 0
        with sd.InputStream(device=input_device, samplerate=16000, channels=1,
                            dtype="float32", blocksize=320, callback=callback):
            while stop is None or not stop.is_set():
                try:
                    frame = frames.get(timeout=0.1)
                except queue.Empty:
                    continue
                if self.audio_filter is not None:
                    frame = self.audio_filter(frame)
                voiced = np.sqrt(np.mean(frame ** 2)) >= sensitivity
                if voiced:
                    active.append(frame)
                    quiet = 0
                elif active:
                    active.append(frame)
                    quiet += len(frame)
                    if quiet >= silence_seconds * 16000:
                        audio = np.concatenate(active)
                        active, quiet = [], 0
                        text, language = self.transcribe(audio)
                        if text:
                            yield text, language
