from ..contracts import PipelineAdapters
from .fake.asr import FakeASR
from .fake.mt import FakeMT
from .fake.tts import FakeTTS


def build_adapters_from_env(settings: object) -> PipelineAdapters:
    asr_provider = getattr(settings, "asr_provider", "fake").lower()
    mt_provider = getattr(settings, "mt_provider", "fake").lower()
    tts_provider = getattr(settings, "tts_provider", "fake").lower()

    if asr_provider == "fake":
        asr = FakeASR()
    elif asr_provider == "openai":
        from .openai.asr import OpenAIASR  # type: ignore[import]
        asr = OpenAIASR(settings)  # type: ignore[assignment]
    elif asr_provider == "local":
        from .local.asr import LocalASR  # type: ignore[import]
        asr = LocalASR(settings)  # type: ignore[assignment]
    else:
        raise ValueError(f"Unknown ASR provider: {asr_provider!r}")

    if mt_provider == "fake":
        mt = FakeMT()
    elif mt_provider == "openai":
        from .openai.mt import OpenAIMT  # type: ignore[import]
        mt = OpenAIMT(settings)  # type: ignore[assignment]
    elif mt_provider == "local":
        from .local.mt import LocalMT  # type: ignore[import]
        mt = LocalMT(settings)  # type: ignore[assignment]
    else:
        raise ValueError(f"Unknown MT provider: {mt_provider!r}")

    if tts_provider == "fake":
        tts = FakeTTS()
    elif tts_provider == "openai":
        from .openai.tts import OpenAITTS  # type: ignore[import]
        tts = OpenAITTS(settings)  # type: ignore[assignment]
    elif tts_provider == "local":
        from .local.tts import LocalTTSAdapter  # type: ignore[import]
        tts = LocalTTSAdapter(settings)  # type: ignore[assignment]
    else:
        raise ValueError(f"Unknown TTS provider: {tts_provider!r}")

    return PipelineAdapters(asr=asr, mt=mt, tts=tts)
