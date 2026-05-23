import asyncio
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from speech_translator.audio.workspace import AudioStore
from speech_translator.errors import AppError
from speech_translator.observability import request_id_var
from speech_translator.providers.registry import build_adapters_from_env

from .http.audio_store import router as audio_router
from .http.translate_audio import router as translate_router
from .http.translate_text import router as translate_text_router
from .logging_config import configure_json_logging
from .settings import Settings

configure_json_logging()
_settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    app.state.settings = _settings
    app.state.audio_store = AudioStore(_settings.audio_workspace_dir, _settings.audio_ttl_seconds)
    app.state.adapters = build_adapters_from_env(_settings)
    sweeper = asyncio.create_task(app.state.audio_store.run_sweeper())
    yield
    sweeper.cancel()
    await asyncio.gather(sweeper, return_exceptions=True)


app = FastAPI(title="Speech Translator API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)


@app.middleware("http")
async def attach_request_id(request: Request, call_next):  # type: ignore[no-untyped-def]
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    token = request_id_var.set(request_id)
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        request_id_var.reset(token)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "request_id": getattr(request.state, "request_id", "unknown"),
            }
        },
    )


@app.exception_handler(PydanticValidationError)
async def pydantic_error_handler(request: Request, exc: PydanticValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": str(exc),
                "request_id": getattr(request.state, "request_id", "unknown"),
            }
        },
    )


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": str(exc),
                "request_id": getattr(request.state, "request_id", "unknown"),
            }
        },
    )


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


app.include_router(translate_router)
app.include_router(translate_text_router)
app.include_router(audio_router)
