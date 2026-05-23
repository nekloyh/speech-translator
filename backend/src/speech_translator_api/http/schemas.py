from pydantic import BaseModel, Field

from speech_translator.contracts import (
    SUPPORTED_LANGUAGES,
    SupportedLanguage,
    VoiceChoice,
)


class TranscriptOut(BaseModel):
    text: str
    source_language: SupportedLanguage
    duration_seconds: float


class TranslationOut(BaseModel):
    text: str
    target_language: SupportedLanguage


class AudioOut(BaseModel):
    url: str
    mime_type: str
    expires_at: str
    duration_seconds: float


class TranslateAudioResponse(BaseModel):
    request_id: str
    transcript: TranscriptOut
    translation: TranslationOut
    audio: AudioOut


class TranslateTextIn(BaseModel):
    text: str
    source_language: str = Field(json_schema_extra={"enum": list(SUPPORTED_LANGUAGES)})
    target_language: str = Field(json_schema_extra={"enum": list(SUPPORTED_LANGUAGES)})
    style: str = ""
    voice: VoiceChoice = "default"


class ErrorDetail(BaseModel):
    code: str
    message: str
    request_id: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
