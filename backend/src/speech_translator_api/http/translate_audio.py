from typing import Annotated

from fastapi import APIRouter, Form, Request, UploadFile

from speech_translator.audio.validation import validate_audio
from speech_translator.audio.workspace import AudioStore
from speech_translator.contracts import (
    PipelineAdapters,
    SUPPORTED_LANGUAGES,
    TranslateAudioRequest,
    VOICE_CHOICES,
)
from speech_translator.runner import run_pipeline

from .schemas import AudioOut, ErrorResponse, TranslateAudioResponse, TranscriptOut, TranslationOut

router = APIRouter()

ERROR_RESPONSES = {
    400: {"model": ErrorResponse},
    413: {"model": ErrorResponse},
    415: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
    502: {"model": ErrorResponse},
}


@router.post(
    "/api/v1/translate-audio",
    response_model=TranslateAudioResponse,
    responses=ERROR_RESPONSES,
)
async def translate_audio(
    request: Request,
    file: UploadFile,
    source_language: Annotated[
        str, Form(json_schema_extra={"enum": list(SUPPORTED_LANGUAGES)})
    ],
    target_language: Annotated[
        str, Form(json_schema_extra={"enum": list(SUPPORTED_LANGUAGES)})
    ],
    style: Annotated[str, Form()] = "",
    voice: Annotated[str, Form(json_schema_extra={"enum": list(VOICE_CHOICES)})] = "default",
) -> TranslateAudioResponse:
    settings = request.app.state.settings
    audio_store: AudioStore = request.app.state.audio_store
    adapters: PipelineAdapters = request.app.state.adapters
    request_id: str = request.state.request_id

    audio_bytes = await file.read()

    validate_audio(
        filename=file.filename or "upload.wav",
        data=audio_bytes,
        source_language=source_language,
        target_language=target_language,
        style=style,
        max_bytes=settings.max_upload_bytes,
        max_duration_seconds=settings.max_audio_duration_seconds,
    )

    pipeline_request = TranslateAudioRequest(
        source_language=source_language,
        target_language=target_language,
        style=style,
        voice=voice,
    )

    result = await run_pipeline(adapters, pipeline_request, audio_bytes)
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
