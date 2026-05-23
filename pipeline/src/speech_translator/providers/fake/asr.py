import hashlib

from ...contracts import SupportedLanguage, TranscriptResult

# sha256 of pipeline/tests/fixtures/hello.wav → transcript override
_FIXTURE_OVERRIDES: dict[str, str] = {
    "dddeda11add1716cb11cc7157566a33e1cd1e596798ceb92a0c420f8eee631cf": "Hello",
}


class FakeASR:
    provider = "fake"
    model = "fake"

    async def transcribe(self, audio: bytes, source_language: SupportedLanguage) -> TranscriptResult:
        digest = hashlib.sha256(audio).hexdigest()
        text = _FIXTURE_OVERRIDES.get(digest, f"[fake transcript of {len(audio)} bytes in {source_language}]")
        return TranscriptResult(text=text, source_language=source_language, duration_seconds=0.1)
