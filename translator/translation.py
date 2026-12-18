"""Local bidirectional translation using Argos/CTranslate2."""
from threading import RLock
from argostranslate import package
import ctranslate2
from pathlib import Path

class Translation:
    def __init__(self, device="cpu", backend="marian"):
        self.backend = backend
        self.device = device
        self.lock = RLock()
        self.models = {}

    def translate(self, text, source, target=None):
        source = source.lower().split("-")[0]
        target = target or ("en" if source == "es" else "es")
        if source not in ("es", "en") or target not in ("es", "en"):
            raise ValueError("Supported languages: es, en")
        if not text.strip() or source == target:
            return text
        with self.lock:
            pair = source, target
            if self.backend == 'marian':
                from transformers import MarianMTModel, MarianTokenizer
                import torch
                if pair not in self.models:
                    name = f'Helsinki-NLP/opus-mt-{source}-{target}'
                    self.models[pair] = (MarianTokenizer.from_pretrained(name), MarianMTModel.from_pretrained(name).to(self.device).eval())
                tokenizer, engine = self.models[pair]
                inputs = tokenizer(text, return_tensors='pt').to(self.device)
                with torch.inference_mode():
                    output = engine.generate(**inputs)
                return tokenizer.decode(output[0], skip_special_tokens=True)
            if pair not in self.models:
                installed = package.get_installed_packages()
                if not any(p.from_code == source and p.to_code == target for p in installed):
                    package.update_package_index()
                    p = next(p for p in package.get_available_packages() if p.from_code == source and p.to_code == target)
                    package.install_from_path(p.download())
                p = next(p for p in package.get_installed_packages() if p.from_code == source and p.to_code == target)
                self.models[pair] = (p.tokenizer, ctranslate2.Translator(str(Path(p.package_path)/'model'), device='cpu', compute_type='int8'))
            tokenizer, engine = self.models[pair]
            return tokenizer.decode(engine.translate_batch([tokenizer.encode(text)])[0].hypotheses[0])

    def translate_recognition(self, result):
        text, language = result
        return self.translate(text, language)
