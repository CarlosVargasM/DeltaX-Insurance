"""Local bidirectional translation using Argos/CTranslate2."""
from threading import RLock
from argostranslate import package, translate

class Translation:
    def __init__(self, device="cpu"):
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
            if pair not in self.models:
                installed = package.get_installed_packages()
                if not any(p.from_code == source and p.to_code == target for p in installed):
                    package.update_package_index()
                    p = next(p for p in package.get_available_packages() if p.from_code == source and p.to_code == target)
                    package.install_from_path(p.download())
                languages = {l.code:l for l in translate.get_installed_languages()}
                self.models[pair] = languages[source].get_translation(languages[target])
            return self.models[pair].translate(text)

    def translate_recognition(self, result):
        text, language = result
        return self.translate(text, language)
