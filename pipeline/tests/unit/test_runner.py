import pytest

from speech_translator.contracts import (
    PipelineAdapters,
    TranscriptResult,
    TranslateAudioRequest,
    TranslateTextRequest,
    TranslationResult,
)
from speech_translator.errors import ProviderError
from speech_translator.runner import run_pipeline, run_text_pipeline


class SpyASR:
    def __init__(self, text: str = "hello") -> None:
        self.text = text

    async def transcribe(self, audio, source_language):
        return TranscriptResult(text=self.text, source_language=source_language, duration_seconds=1.0)


class SpyMT:
    def __init__(self, text: str = "hola") -> None:
        self.text = text
        self.received_style: str = ""

    async def translate(self, text, source_language, target_language, style):
        self.received_style = style
        return TranslationResult(text=self.text, target_language=target_language)


class SpyTTS:
    def __init__(self) -> None:
        self.received_style: str = ""
        self.received_text: str = ""

    async def synthesize(self, text, target_language, voice, style):
        self.received_text = text
        self.received_style = style
        return (b"audio", 2.5)


class BrokenASR:
    async def transcribe(self, audio, source_language):
        raise RuntimeError("ASR exploded")


class BrokenMT:
    async def translate(self, text, source_language, target_language, style):
        raise RuntimeError("MT exploded")


class BrokenTTS:
    async def synthesize(self, text, target_language, voice, style):
        raise RuntimeError("TTS exploded")


def _request(**kwargs) -> TranslateAudioRequest:
    defaults = {"source_language": "en", "target_language": "es", "style": "", "voice": "default"}
    return TranslateAudioRequest(**{**defaults, **kwargs})


def _text_request(**kwargs) -> TranslateTextRequest:
    defaults = {
        "text": "hello",
        "source_language": "en",
        "target_language": "es",
        "style": "",
        "voice": "default",
    }
    return TranslateTextRequest(**{**defaults, **kwargs})


async def test_happy_path_chains_stages():
    asr, mt, tts = SpyASR("hello"), SpyMT("hola"), SpyTTS()
    adapters = PipelineAdapters(asr=asr, mt=mt, tts=tts)
    result = await run_pipeline(adapters, _request(), b"audio")

    assert result.transcript.text == "hello"
    assert result.translation.text == "hola"
    assert result.tts_audio == b"audio"
    assert result.tts_duration_seconds == 2.5


async def test_style_reaches_mt_and_tts():
    mt, tts = SpyMT(), SpyTTS()
    adapters = PipelineAdapters(asr=SpyASR(), mt=mt, tts=tts)
    await run_pipeline(adapters, _request(style="casual"), b"x")

    assert mt.received_style == "casual"
    assert tts.received_style == "casual"


async def test_translation_text_flows_to_tts():
    mt, tts = SpyMT("bonjour"), SpyTTS()
    adapters = PipelineAdapters(asr=SpyASR(), mt=mt, tts=tts)
    await run_pipeline(adapters, _request(target_language="fr"), b"x")

    assert tts.received_text == "bonjour"


async def test_asr_failure_raises_provider_error():
    adapters = PipelineAdapters(asr=BrokenASR(), mt=SpyMT(), tts=SpyTTS())
    with pytest.raises(ProviderError, match="ASR stage failed"):
        await run_pipeline(adapters, _request(), b"x")


async def test_mt_failure_raises_provider_error():
    adapters = PipelineAdapters(asr=SpyASR(), mt=BrokenMT(), tts=SpyTTS())
    with pytest.raises(ProviderError, match="Translation stage failed"):
        await run_pipeline(adapters, _request(), b"x")


async def test_tts_failure_raises_provider_error():
    adapters = PipelineAdapters(asr=SpyASR(), mt=SpyMT(), tts=BrokenTTS())
    with pytest.raises(ProviderError, match="TTS stage failed"):
        await run_pipeline(adapters, _request(), b"x")


async def test_text_pipeline_skips_asr_and_chains_mt_to_tts():
    mt, tts = SpyMT("hola"), SpyTTS()
    adapters = PipelineAdapters(asr=BrokenASR(), mt=mt, tts=tts)

    result = await run_text_pipeline(adapters, _text_request(style="casual"))

    assert result.transcript.text == "hello"
    assert result.transcript.duration_seconds == 0.0
    assert result.translation.text == "hola"
    assert tts.received_text == "hola"
    assert mt.received_style == "casual"
    assert tts.received_style == "casual"


async def test_text_pipeline_mt_failure_raises_provider_error():
    adapters = PipelineAdapters(asr=BrokenASR(), mt=BrokenMT(), tts=SpyTTS())
    with pytest.raises(ProviderError, match="Translation stage failed"):
        await run_text_pipeline(adapters, _text_request())


async def test_text_pipeline_tts_failure_raises_provider_error():
    adapters = PipelineAdapters(asr=BrokenASR(), mt=SpyMT(), tts=BrokenTTS())
    with pytest.raises(ProviderError, match="TTS stage failed"):
        await run_text_pipeline(adapters, _text_request())
