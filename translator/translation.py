"""Bidirectional Spanish/English text translation, independent of audio."""
from threading import RLock
import torch
from transformers import MarianMTModel, MarianTokenizer

class Translation:
    MODELS = {
        ("es", "en"): "Helsinki-NLP/opus-mt-es-en",
        ("en", "es"): "Helsinki-NLP/opus-mt-en-es",
    }

    def __init__(self, device="cpu"):
        self.device = device
        self.models = {}
        self.lock = RLock()

    def translate(self, text, source, target=None):
        source = source.lower().split("-")[0]
        if source not in ("es", "en"):
            raise ValueError("Supported languages: es, en")
        target = target or ("en" if source == "es" else "es")
        if target not in ("es", "en"):
            raise ValueError("Supported languages: es, en")
        if not text.strip() or source == target:
            return text
        pair = (source, target)
        with self.lock:
            if pair not in self.models:
                name = self.MODELS[pair]
                tokenizer = MarianTokenizer.from_pretrained(name)
                model = MarianMTModel.from_pretrained(name).to(self.device).eval()
                self.models[pair] = tokenizer, model
            tokenizer, model = self.models[pair]
            inputs = tokenizer([text], return_tensors="pt", padding=True).to(self.device)
            if inputs["input_ids"].shape[-1] > model.config.max_position_embeddings:
                raise ValueError("Input exceeds model context; segment before translating")
            with torch.inference_mode():
                output = model.generate(**inputs)
            return tokenizer.decode(output[0], skip_special_tokens=True)

    def translate_recognition(self, result):
        text, language = result
        return self.translate(text, language)
