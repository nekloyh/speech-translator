import io
import wave

import pytest

from speech_translator.audio.validation import validate_audio
from speech_translator.errors import (
    AudioTooLarge,
    AudioTooLong,
    InvalidAudioFormat,
    StyleTooLong,
    UnsupportedLanguage,
)

MAX_BYTES = 26_214_400
MAX_DURATION = 600.0


def _call(
    filename="test.wav",
    data=b"",
    source_language="en",
    target_language="es",
    style="",
    max_bytes=MAX_BYTES,
    max_duration=MAX_DURATION,
):
    validate_audio(
        filename=filename,
        data=data,
        source_language=source_language,
        target_language=target_language,
        style=style,
        max_bytes=max_bytes,
        max_duration_seconds=max_duration,
    )


def _make_wav(duration_seconds: float, sample_rate: int = 8000) -> bytes:
    n_frames = int(duration_seconds * sample_rate)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00" * n_frames)
    return buf.getvalue()


def test_happy_path():
    data = _make_wav(1.0)
    _call(data=data)  # no exception


def test_audio_too_large():
    with pytest.raises(AudioTooLarge):
        _call(filename="big.wav", data=b"x" * (MAX_BYTES + 1))


def test_invalid_format():
    with pytest.raises(InvalidAudioFormat):
        _call(filename="audio.txt", data=b"data")


def test_unsupported_source_language():
    data = _make_wav(1.0)
    with pytest.raises(UnsupportedLanguage):
        _call(data=data, source_language="vi")


def test_unsupported_target_language():
    data = _make_wav(1.0)
    with pytest.raises(UnsupportedLanguage):
        _call(data=data, target_language="pt")


def test_style_too_long():
    data = _make_wav(1.0)
    with pytest.raises(StyleTooLong):
        _call(data=data, style="x" * 201)


def test_style_at_limit_passes():
    data = _make_wav(1.0)
    _call(data=data, style="x" * 200)  # no exception


def test_audio_too_long():
    data = _make_wav(MAX_DURATION + 10)
    with pytest.raises(AudioTooLong):
        _call(data=data, max_duration=MAX_DURATION)


def test_no_extension_rejected():
    with pytest.raises(InvalidAudioFormat):
        _call(filename="noext", data=b"data")
