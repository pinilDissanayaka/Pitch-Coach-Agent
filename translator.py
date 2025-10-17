from googletrans import Translator
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class TranslationService:
    def __init__(self):
        self.translator = Translator()

    def detect_and_translate(self, text: str, target_lang: str = "en") -> Tuple[str, str, str]:
        """
        Detect language and translate text.

        Args:
            text: The text to translate
            target_lang: Target language code (default: "en")

        Returns:
            Tuple of (detected_language, translated_text, original_text)
        """
        try:
            # Detect language
            detection = self.translator.detect(text)
            detected_lang = detection.lang
            confidence = detection.confidence

            logger.info(f"Detected language: {detected_lang} (confidence: {confidence})")

            # If already in target language, return as is
            if detected_lang == target_lang:
                return detected_lang, text, text

            # Translate to target language
            translation = self.translator.translate(text, src=detected_lang, dest=target_lang)
            translated_text = translation.text

            logger.info(f"Translated from {detected_lang} to {target_lang}")

            return detected_lang, translated_text, text

        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            # Fallback: assume English if translation fails
            return "en", text, text

    def translate_to_language(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Translate text from source language to target language.

        Args:
            text: The text to translate
            source_lang: Source language code
            target_lang: Target language code

        Returns:
            Translated text
        """
        try:
            if source_lang == target_lang:
                return text

            translation = self.translator.translate(text, src=source_lang, dest=target_lang)
            return translation.text

        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return text

    def get_language_name(self, lang_code: str) -> str:
        """Get human-readable language name from code."""
        language_names = {
            "en": "English",
            "si": "Sinhala",
            "ta": "Tamil",
            "hi": "Hindi",
            "ur": "Urdu"
        }
        return language_names.get(lang_code, lang_code.upper())


# Global translator instance
translator_service = TranslationService()
