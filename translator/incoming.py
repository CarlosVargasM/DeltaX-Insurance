"""Incoming meeting speech: English audio to Spanish text."""
import numpy as np
import torch
from faster_whisper import WhisperModel
from transformers import MarianMTModel, MarianTokenizer

class Incoming:
    def __init__(self, device="cpu", asr=None):
        self.device = device
        self.asr = asr if asr is not None else WhisperModel("small", device=device, compute_type="int8")
        name = "Helsinki-NLP/opus-mt-en-es"
        self.tokenizer = MarianTokenizer.from_pretrained(name)
        self.model = MarianMTModel.from_pretrained(name).to(device).eval()

    def translate(self, audio):
        segments, _ = self.asr.transcribe(np.asarray(audio, dtype=np.float32), language="en", vad_filter=True)
        original = " ".join(s.text.strip() for s in segments).strip()
        if not original:
            return None
        tokens = self.tokenizer([original], return_tensors="pt", padding=True).to(self.device)
        with torch.inference_mode():
            output = self.model.generate(**tokens)
        return original, self.tokenizer.decode(output[0], skip_special_tokens=True)
