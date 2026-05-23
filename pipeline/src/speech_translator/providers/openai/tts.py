from __future__ import annotations

from typing import Any

from ...contracts import SupportedLanguage, VoiceChoice
from ...errors import ProviderError


class OpenAITTS:
    provider = "openai"
    default_voice_per_language: dict[str, str] = {
        "en": "nova",
        "es": "nova",
        "fr": "shimmer",
        "de": "echo",
        "ja": "alloy",
        "zh": "alloy",
    }

    def __init__(self, settings: object, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client

    @property
    def model(self) -> str:
        return getattr(self._settings, "openai_tts_model", "")

    def _get_client(self) -> Any:
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=getattr(self._settings, "openai_api_key", ""))
        return self._client

    async def synthesize(
        self,
        text: str,
        target_language: SupportedLanguage,
        voice: VoiceChoice,
        style: str,
    ) -> tuple[bytes, float]:
        resolved_voice = self.resolve_voice(target_language, voice)
        request = {
            "model": getattr(self._settings, "openai_tts_model", "gpt-4o-mini-tts"),
            "voice": resolved_voice,
            "input": text,
            "response_format": "mp3",
        }
        style_instruction = style.strip()
        if style_instruction:
            request["instructions"] = style_instruction

        try:
            response = await self._get_client().audio.speech.create(**request)
        except Exception as exc:
            raise ProviderError(f"OpenAI TTS failed: {exc}") from exc

        content = getattr(response, "content", None)
        if not isinstance(content, bytes):
            try:
                content = bytes(response)
            except Exception as exc:
                raise ProviderError(f"OpenAI TTS returned unreadable audio: {exc}") from exc

        return (content, 0.0)

    def resolve_voice(self, target_language: SupportedLanguage, voice: VoiceChoice) -> str:
        if voice != "default":
            return voice

        override = getattr(self._settings, "openai_tts_default_voice", "").strip()
        if override:
            return override

        return self.default_voice_per_language[target_language]
