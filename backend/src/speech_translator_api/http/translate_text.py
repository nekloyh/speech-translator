from fastapi import APIRouter, Request

from speech_translator.audio.workspace import AudioStore
from speech_translator.contracts import (
    PipelineAdapters,
    SUPPORTED_LANGUAGES,
    VOICE_CHOICES,
    TranslateTextRequest,
)
from speech_translator.errors import StyleTooLong, UnsupportedLanguage, ValidationError
from speech_translator.runner import run_text_pipeline

from .schemas import (
    AudioOut,
    ErrorResponse,
    TranslateAudioResponse,
    TranslateTextIn,
    TranscriptOut,
    TranslationOut,
)

router = APIRouter()

ERROR_RESPONSES = {
    400: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
    502: {"model": ErrorResponse},
}


@router.post(
    "/api/v1/translate-text",
    response_model=TranslateAudioResponse,
    responses=ERROR_RESPONSES,
)
async def translate_text(
    payload: TranslateTextIn,
    request: Request,
) -> TranslateAudioResponse:
    audio_store: AudioStore = request.app.state.audio_store
    adapters: PipelineAdapters = request.app.state.adapters
    request_id: str = request.state.request_id

    if payload.source_language not in SUPPORTED_LANGUAGES or payload.target_language not in SUPPORTED_LANGUAGES:
        raise UnsupportedLanguage(
            f"Language pair {payload.source_language!r} → {payload.target_language!r} not supported. "
            f"Supported: {SUPPORTED_LANGUAGES}"
        )
    if len(payload.style) > 200:
        raise StyleTooLong("Style hint exceeds 200 characters.")
    if payload.voice not in VOICE_CHOICES:
        raise ValidationError(f"Voice {payload.voice!r} is not supported. Supported: {VOICE_CHOICES}")

    pipeline_request = TranslateTextRequest(
        text=payload.text,
        source_language=payload.source_language,
        target_language=payload.target_language,
        style=payload.style,
        voice=payload.voice,
    )

    result = await run_text_pipeline(adapters, pipeline_request)
    audio_ref = audio_store.put(result.tts_audio, result.tts_duration_seconds)

    return TranslateAudioResponse(
        request_id=request_id,
        transcript=TranscriptOut(
            text=result.transcript.text,
            source_language=result.transcript.source_language,
            duration_seconds=result.transcript.duration_seconds,
        ),
        translation=TranslationOut(
            text=result.translation.text,
            target_language=result.translation.target_language,
        ),
        audio=AudioOut(
            url=f"/api/v1/audio/{audio_ref.id}",
            mime_type="audio/mpeg",
            expires_at=audio_ref.expires_at.isoformat(),
            duration_seconds=audio_ref.duration_seconds,
        ),
    )
