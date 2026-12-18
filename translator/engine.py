"""Local Spanish-to-English voice translation prototype."""
import numpy as np
from faster_whisper import WhisperModel
from transformers import MarianMTModel, MarianTokenizer
from qwen_tts import Qwen3TTSModel
import torch

class Engine:
    def __init__(self, reference_audio, reference_text, device="cpu"):
        self.device = device
        self.asr = WhisperModel("small", device=device, compute_type="int8")
        self.tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-es-en")
        self.mt = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-es-en").to(device)
        self.tts = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-0.6B-Base",
            device_map=device, dtype=torch.float32 if device=="cpu" else torch.bfloat16)
        self.voice = self.tts.create_voice_clone_prompt(ref_audio=reference_audio, ref_text=reference_text)

    def translate(self, audio):
        segments, _ = self.asr.transcribe(np.asarray(audio,dtype=np.float32), language="es", vad_filter=True)
        original = " ".join(s.text.strip() for s in segments).strip()
        if not original:
            return None
        tokens = self.tokenizer([original], return_tensors="pt", padding=True).to(self.device)
        with torch.inference_mode():
            translated = self.tokenizer.decode(self.mt.generate(**tokens)[0], skip_special_tokens=True)
        waves, rate = self.tts.generate_voice_clone(text=translated, language="English", voice_clone_prompt=self.voice)
        return original, translated, waves[0], rate
