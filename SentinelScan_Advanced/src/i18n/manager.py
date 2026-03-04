import json
import os

class LanguageManager:
    def __init__(self, locale_path="src/i18n"):
        self.locale_path = locale_path
        self.current_lang = "en"
        self.translations = {}
        self.load_language("en")

    def load_language(self, lang_code):
        try:
            file_path = os.path.join(os.getcwd(), "SentinelScan_Advanced", self.locale_path, f"{lang_code}.json")
            if not os.path.exists(file_path):
                # Fallback for relative path when running from different contexts
                file_path = os.path.join(self.locale_path, f"{lang_code}.json")
                
            with open(file_path, "r", encoding="utf-8") as f:
                self.translations = json.load(f)
            self.current_lang = lang_code
        except Exception as e:
            print(f"[Error] Failed to load language {lang_code}: {e}")
            # Fallback to empty to avoid crashes, or keep previous
            if not self.translations:
                self.translations = {}

    def tr(self, key):
        return self.translations.get(key, key)
