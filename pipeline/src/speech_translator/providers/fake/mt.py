from ...contracts import SupportedLanguage, TranslationResult

# text → {target_language → translation} fixture overrides
_FIXTURE_OVERRIDES: dict[str, dict[str, str]] = {
    "Hello": {"es": "Hola", "fr": "Bonjour", "de": "Hallo", "ja": "こんにちは", "zh": "你好"},
}


class FakeMT:
    provider = "fake"
    model = "fake"

    async def translate(
        self,
        text: str,
        source_language: SupportedLanguage,
        target_language: SupportedLanguage,
        style: str,
    ) -> TranslationResult:
        lang_overrides = _FIXTURE_OVERRIDES.get(text, {})
        translated = lang_overrides.get(target_language, f"[fake {target_language} translation: {text}]")
        return TranslationResult(text=translated, target_language=target_language)
