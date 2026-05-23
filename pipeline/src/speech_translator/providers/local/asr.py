from __future__ import annotations

import asyncio
from typing import Any

from ...contracts import SupportedLanguage, TranscriptResult
from ...errors import ProviderError


class LocalASR:
    provider = "local"

    def __init__(self, settings: object, model: Any | None = None) -> None:
        self._settings = settings
        self._whisper_model = model

    @property
    def model(self) -> str:
        return getattr(self._settings, "local_asr_model", "")

    def _get_model(self) -> Any:
        if self._whisper_model is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise ProviderError(
                    "faster-whisper is not installed. Install the `local` "
                    "optional dependency group: `uv sync --extra local`."
                ) from exc

            model_name = getattr(self._settings, "local_asr_model", "large-v3-turbo")
            self._whisper_model = WhisperModel(model_name)
        return self._whisper_model

    async def transcribe(self, audio: bytes, source_language: SupportedLanguage) -> TranscriptResult:
        try:
            text, duration = await asyncio.to_thread(self._transcribe_sync, audio, source_language)
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"Local ASR (faster-whisper) failed: {exc}") from exc

        if not text:
            raise ProviderError("Local ASR returned an empty transcript.")

        return TranscriptResult(
            text=text,
            source_language=source_language,
            duration_seconds=float(duration or 0.0),
        )

    def _transcribe_sync(self, audio: bytes, source_language: SupportedLanguage) -> tuple[str, float]:
        import io

        whisper = self._get_model()
        segments, info = whisper.transcribe(io.BytesIO(audio), language=source_language)
        text = "".join(segment.text for segment in segments).strip()
        duration = float(getattr(info, "duration", 0.0) or 0.0)
        return text, duration
