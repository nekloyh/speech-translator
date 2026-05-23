from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol, get_args, runtime_checkable

from pydantic import BaseModel, Field

SupportedLanguage = Literal["en", "es", "fr", "de", "ja", "zh"]
SUPPORTED_LANGUAGES: tuple[str, ...] = get_args(SupportedLanguage)

VoiceChoice = Literal["default", "alloy", "echo", "fable", "onyx", "nova", "shimmer"]
VOICE_CHOICES: tuple[str, ...] = get_args(VoiceChoice)


class TranslateAudioRequest(BaseModel):
    source_language: SupportedLanguage
    target_language: SupportedLanguage
    style: str = Field("", max_length=200)
    voice: VoiceChoice = "default"


class TranslateTextRequest(BaseModel):
    text: str
    source_language: SupportedLanguage
    target_language: SupportedLanguage
    style: str = Field("", max_length=200)
    voice: VoiceChoice = "default"


class TranscriptResult(BaseModel):
    text: str
    source_language: SupportedLanguage
    duration_seconds: float


class TranslationResult(BaseModel):
    text: str
    target_language: SupportedLanguage


class AudioRef(BaseModel):
    id: str
    expires_at: datetime
    duration_seconds: float


@dataclass
class PipelineResult:
    transcript: TranscriptResult
    translation: TranslationResult
    tts_audio: bytes
    tts_duration_seconds: float


@runtime_checkable
class ASRAdapter(Protocol):
    async def transcribe(
        self, audio: bytes, source_language: SupportedLanguage
    ) -> TranscriptResult: ...


@runtime_checkable
class TranslationAdapter(Protocol):
    async def translate(
        self,
        text: str,
        source_language: SupportedLanguage,
        target_language: SupportedLanguage,
        style: str,
    ) -> TranslationResult: ...


@runtime_checkable
class TTSAdapter(Protocol):
    async def synthesize(
        self,
        text: str,
        target_language: SupportedLanguage,
        voice: VoiceChoice,
        style: str,
    ) -> tuple[bytes, float]: ...


class PipelineAdapters:
    def __init__(self, asr: ASRAdapter, mt: TranslationAdapter, tts: TTSAdapter) -> None:
        self.asr = asr
        self.mt = mt
        self.tts = tts
