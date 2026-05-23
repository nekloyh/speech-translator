import io
import wave

from ..contracts import SUPPORTED_LANGUAGES
from ..errors import (
    AudioTooLarge,
    AudioTooLong,
    InvalidAudioFormat,
    StyleTooLong,
    UnsupportedLanguage,
)

ACCEPTED_EXTENSIONS = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}

# Rough bytes-per-second for estimating duration of compressed formats
_FORMAT_BPS = {
    ".mp3": 16_000,
    ".mp4": 20_000,
    ".m4a": 20_000,
    ".mpeg": 16_000,
    ".mpga": 16_000,
    ".ogg": 12_000,
    ".webm": 15_000,
    ".flac": 50_000,
}


def _wav_duration(data: bytes) -> float:
    try:
        with wave.open(io.BytesIO(data)) as wf:
            return wf.getnframes() / wf.getframerate()
    except Exception as exc:
        raise InvalidAudioFormat(f"Cannot parse WAV file: {exc}") from exc


def _estimate_duration(data: bytes, ext: str) -> float:
    if ext == ".wav":
        return _wav_duration(data)
    bps = _FORMAT_BPS.get(ext, 16_000)
    return len(data) / bps


def validate_audio(
    filename: str,
    data: bytes,
    source_language: str,
    target_language: str,
    style: str,
    max_bytes: int,
    max_duration_seconds: float,
) -> None:
    if len(data) > max_bytes:
        raise AudioTooLarge(
            f"File too large ({len(data)} bytes). Maximum is {max_bytes} bytes."
        )

    ext = ("." + filename.rsplit(".", 1)[-1]).lower() if "." in filename else ""
    if ext not in ACCEPTED_EXTENSIONS:
        raise InvalidAudioFormat(
            f"Format {ext!r} not accepted. Accepted: {sorted(ACCEPTED_EXTENSIONS)}"
        )

    if source_language not in SUPPORTED_LANGUAGES or target_language not in SUPPORTED_LANGUAGES:
        raise UnsupportedLanguage(
            f"Language pair {source_language!r} → {target_language!r} not supported. "
            f"Supported: {SUPPORTED_LANGUAGES}"
        )

    if len(style) > 200:
        raise StyleTooLong("Style hint exceeds 200 characters.")

    duration = _estimate_duration(data, ext)
    if duration > max_duration_seconds:
        raise AudioTooLong(
            f"Audio duration ~{duration:.0f}s exceeds maximum {max_duration_seconds}s."
        )
