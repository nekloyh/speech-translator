from __future__ import annotations

from typing import Any

from ...contracts import SupportedLanguage, TranscriptResult
from ...errors import ProviderError


class OpenAIASR:
    def __init__(self, settings: object, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client

    def _get_client(self) -> Any:
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=getattr(self._settings, "openai_api_key", ""))
        return self._client

    async def transcribe(self, audio: bytes, source_language: SupportedLanguage) -> TranscriptResult:
        model = getattr(self._settings, "openai_transcribe_model", "gpt-4o-mini-transcribe")
        try:
            response = await self._get_client().audio.transcriptions.create(
                model=model,
                file=("audio.wav", audio, "audio/wav"),
                language=source_language,
                response_format=_response_format_for_model(model),
            )
        except Exception as exc:
            raise ProviderError(f"OpenAI ASR failed: {exc}") from exc

        text = _read_field(response, "text")
        duration = _read_duration(response)
        if not text:
            raise ProviderError("OpenAI ASR returned an empty transcript.")

        return TranscriptResult(
            text=str(text),
            source_language=source_language,
            duration_seconds=float(duration or 0.0),
        )


def _read_field(value: Any, key: str, default: Any = "") -> Any:
    if isinstance(value, dict):
        return value.get(key, default)
    return getattr(value, key, default)


def _response_format_for_model(model: str) -> str:
    if model.startswith(("gpt-4o-transcribe", "gpt-4o-mini-transcribe")):
        return "json"
    return "verbose_json"


def _read_duration(response: Any) -> float:
    duration = _read_field(response, "duration", default=None)
    if duration is not None:
        return float(duration or 0.0)

    usage = _read_field(response, "usage", default=None)
    if usage is None:
        return 0.0

    seconds = _read_field(usage, "seconds", default=0.0)
    return float(seconds or 0.0)
