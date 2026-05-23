from __future__ import annotations

from ...contracts import SupportedLanguage, VoiceChoice
from ...errors import ProviderError

_NOT_IMPLEMENTED_MESSAGE = (
    "Local TTS is not yet implemented; a dedicated milestone is required for "
    "Vietnamese-targeted local TTS. See docs/TECHSTACK.md → Deferred — "
    "Vietnamese Output."
)


class LocalTTSAdapter:
    provider = "local"

    def __init__(self, settings: object) -> None:
        self._settings = settings

    @property
    def model(self) -> str:
        return getattr(self._settings, "local_tts_engine", "")

    async def synthesize(
        self,
        text: str,
        target_language: SupportedLanguage,
        voice: VoiceChoice,
        style: str,
    ) -> tuple[bytes, float]:
        engine = getattr(self._settings, "local_tts_engine", "").strip()
        if not engine:
            raise ProviderError(_NOT_IMPLEMENTED_MESSAGE)
        raise ProviderError(
            f"Local TTS engine {engine!r} is not supported. {_NOT_IMPLEMENTED_MESSAGE}"
        )
