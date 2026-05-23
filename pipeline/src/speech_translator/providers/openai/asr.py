from __future__ import annotations

from typing import Any

from ...contracts import SupportedLanguage, TranscriptResult
from ...errors import ProviderError


class OpenAIASR:
    provider = "openai"

    def __init__(self, settings: object, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client

    @property
    def model(self) -> str:
        return getattr(self._settings, "openai_transcribe_model", "")

    def _get_client(self) -> Any:
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=getattr(self._settings, "openai_api_key", ""))
        return self._client

    async def transcribe(self, audio: bytes, source_language: SupportedLanguage) -> TranscriptResult:
        model = getattr(self._settings, "openai_transcribe_model", "gpt-4o-mini-transcribe")
        filename, content_type = _sniff_audio_format(audio)
        try:
            response = await self._get_client().audio.transcriptions.create(
                model=model,
                file=(filename, audio, content_type),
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


def _sniff_audio_format(audio: bytes) -> tuple[str, str]:
    head = audio[:16]
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return ("audio.wav", "audio/wav")
    if head[:4] == b"OggS":
        return ("audio.ogg", "audio/ogg")
    if head[:4] == b"fLaC":
        return ("audio.flac", "audio/flac")
    if head[:3] == b"ID3" or (len(head) >= 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0):
        return ("audio.mp3", "audio/mpeg")
    if head[4:8] == b"ftyp":
        return ("audio.m4a", "audio/mp4")
    if head[:4] == b"\x1a\x45\xdf\xa3":
        return ("audio.webm", "audio/webm")
    return ("audio.wav", "audio/wav")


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
