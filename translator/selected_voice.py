"""Local ONNX Piper voice synthesis."""
from threading import RLock
import numpy as np
from huggingface_hub import hf_hub_download
from piper import PiperVoice

class SelectedVoice:
    PRESETS = {"Ryan": {"en":"en/en_US/ryan/medium/en_US-ryan-medium", "es":"es/es_ES/davefx/medium/es_ES-davefx-medium"}, "Alba": {"en":"en/en_GB/alba/medium/en_GB-alba-medium", "es":"es/es_ES/sharvard/medium/es_ES-sharvard-medium"}}
    def __init__(self, device="cpu"):
        self.lock = RLock()
        self.models = {}
        self.speaker = None

    def voices(self):
        return list(self.PRESETS)

    def select(self, speaker):
        name = next((n for n in self.PRESETS if n.casefold()==speaker.casefold()), None)
        if name is None:
            raise ValueError("Voice unavailable in Piper: "+speaker)
        self.speaker = name

    def synthesize(self, text, language):
        with self.lock:
            path = self.PRESETS[self.speaker][language]
            if path not in self.models:
                model = hf_hub_download("rhasspy/piper-voices", path+".onnx")
                config = hf_hub_download("rhasspy/piper-voices", path+".onnx.json")
                self.models[path] = PiperVoice.load(model, config_path=config)
            chunks = list(self.models[path].synthesize(text))
            return np.concatenate([c.audio_float_array for c in chunks]), chunks[0].sample_rate
