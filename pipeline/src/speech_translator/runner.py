import logging
import time
from typing import Awaitable, Callable, TypeVar

from .contracts import (
    PipelineAdapters,
    PipelineResult,
    TranscriptResult,
    TranslateAudioRequest,
    TranslateTextRequest,
)
from .errors import ProviderError
from .observability import current_request_id

logger = logging.getLogger("speech_translator.pipeline")

T = TypeVar("T")

_STAGE_DISPLAY: dict[str, str] = {"asr": "ASR", "mt": "Translation", "tts": "TTS"}


async def _run_stage(
    stage: str,
    adapter: object,
    work: Callable[[], Awaitable[T]],
) -> T:
    started = time.monotonic()
    provider = getattr(adapter, "provider", "unknown")
    model = getattr(adapter, "model", "")

    try:
        result = await work()
    except ProviderError:
        _log(stage, provider, model, started, status="provider_error", level=logging.WARNING)
        raise
    except Exception as exc:
        _log(stage, provider, model, started, status="error", level=logging.WARNING)
        raise ProviderError(f"{_STAGE_DISPLAY[stage]} stage failed: {exc}") from exc

    _log(stage, provider, model, started, status="ok", level=logging.INFO)
    return result


def _log(stage: str, provider: str, model: str, started: float, *, status: str, level: int) -> None:
    duration_ms = int((time.monotonic() - started) * 1000)
    logger.log(
        level,
        "pipeline stage %s",
        status,
        extra={
            "request_id": current_request_id(),
            "stage": stage,
            "provider": provider,
            "model": model,
            "duration_ms": duration_ms,
            "status": status,
        },
    )


async def run_pipeline(
    adapters: PipelineAdapters,
    request: TranslateAudioRequest,
    audio_bytes: bytes,
) -> PipelineResult:
    transcript = await _run_stage(
        "asr",
        adapters.asr,
        lambda: adapters.asr.transcribe(audio_bytes, request.source_language),
    )

    translation = await _run_stage(
        "mt",
        adapters.mt,
        lambda: adapters.mt.translate(
            transcript.text,
            request.source_language,
            request.target_language,
            request.style,
        ),
    )

    tts_bytes, tts_duration = await _run_stage(
        "tts",
        adapters.tts,
        lambda: adapters.tts.synthesize(
            translation.text,
            request.target_language,
            request.voice,
            request.style,
        ),
    )

    return PipelineResult(
        transcript=transcript,
        translation=translation,
        tts_audio=tts_bytes,
        tts_duration_seconds=tts_duration,
    )


async def run_text_pipeline(
    adapters: PipelineAdapters,
    request: TranslateTextRequest,
) -> PipelineResult:
    transcript = TranscriptResult(
        text=request.text,
        source_language=request.source_language,
        duration_seconds=0.0,
    )

    translation = await _run_stage(
        "mt",
        adapters.mt,
        lambda: adapters.mt.translate(
            request.text,
            request.source_language,
            request.target_language,
            request.style,
        ),
    )

    tts_bytes, tts_duration = await _run_stage(
        "tts",
        adapters.tts,
        lambda: adapters.tts.synthesize(
            translation.text,
            request.target_language,
            request.voice,
            request.style,
        ),
    )

    return PipelineResult(
        transcript=transcript,
        translation=translation,
        tts_audio=tts_bytes,
        tts_duration_seconds=tts_duration,
    )
