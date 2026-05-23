from .contracts import PipelineAdapters, PipelineResult, TranslateAudioRequest
from .errors import ProviderError


async def run_pipeline(
    adapters: PipelineAdapters,
    request: TranslateAudioRequest,
    audio_bytes: bytes,
) -> PipelineResult:
    try:
        transcript = await adapters.asr.transcribe(audio_bytes, request.source_language)
    except ProviderError:
        raise
    except Exception as exc:
        raise ProviderError(f"ASR stage failed: {exc}") from exc

    try:
        translation = await adapters.mt.translate(
            transcript.text,
            request.source_language,
            request.target_language,
            request.style,
        )
    except ProviderError:
        raise
    except Exception as exc:
        raise ProviderError(f"Translation stage failed: {exc}") from exc

    try:
        tts_bytes, tts_duration = await adapters.tts.synthesize(
            translation.text,
            request.target_language,
            request.voice,
            request.style,
        )
    except ProviderError:
        raise
    except Exception as exc:
        raise ProviderError(f"TTS stage failed: {exc}") from exc

    return PipelineResult(
        transcript=transcript,
        translation=translation,
        tts_audio=tts_bytes,
        tts_duration_seconds=tts_duration,
    )
