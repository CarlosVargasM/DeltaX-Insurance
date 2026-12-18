"""Local preset voice synthesis without personal recordings."""
import numpy as np
import torch
from threading import RLock
from qwen_tts import Qwen3TTSModel

class SelectedVoice:
    LANGUAGES = {"es": "Spanish", "en": "English"}

    def __init__(self, device="cpu"):
        self.lock = RLock()
        self.model = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice",
            device_map=device,
            dtype=torch.float32 if device == "cpu" else torch.bfloat16,
            attn_implementation="eager")
        self.speaker = None
        self.device = device
        self.design = None

    def voices(self):
        return list(self.model.get_supported_speakers()) + ['Scottish Gentleman']

    def select(self, speaker):
        available = {name.casefold(): name for name in self.voices()}
        speaker = available.get(speaker.casefold())
        if speaker is None:
            raise ValueError("Unknown voice")
        with self.lock:
            self.speaker = speaker

    def synthesize(self, text, language):
        with self.lock, torch.inference_mode():
            if self.speaker is None:
                raise RuntimeError("Select a voice first")
            if self.speaker == 'Scottish Gentleman':
                if self.design is None:
                    self.design = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map=self.device, dtype=torch.float32 if self.device == 'cpu' else torch.bfloat16, attn_implementation='eager')
                waves, rate = self.design.generate_voice_design(text=text, language=self.LANGUAGES[language], instruct='Mature male voice, deep resonant baritone, Scottish English accent, measured elegant delivery, clear articulation.')
                return np.asarray(waves[0], dtype=np.float32), int(rate)
            waves, rate = self.model.generate_custom_voice(
                text=text, language=self.LANGUAGES[language], speaker=self.speaker)
            return np.asarray(waves[0], dtype=np.float32), int(rate)
