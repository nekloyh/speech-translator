from pydantic import BaseModel


class TranscriptOut(BaseModel):
    text: str
    source_language: str
    duration_seconds: float


class TranslationOut(BaseModel):
    text: str
    target_language: str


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


class ErrorDetail(BaseModel):
    code: str
    message: str
    request_id: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
