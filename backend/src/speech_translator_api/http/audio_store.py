from fastapi import APIRouter, Request
from fastapi.responses import Response

from speech_translator.audio.workspace import AudioStore
from speech_translator.errors import AudioNotFound

from .schemas import ErrorResponse

router = APIRouter()


@router.get(
    "/api/v1/audio/{file_id}",
    response_class=Response,
    responses={
        200: {"content": {"audio/mpeg": {}}},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def get_audio(file_id: str, request: Request) -> Response:
    audio_store: AudioStore = request.app.state.audio_store
    data = audio_store.get(file_id)
    if data is None:
        raise AudioNotFound("Audio not found or has expired.")
    return Response(content=data, media_type="audio/mpeg")
