from __future__ import annotations

import importlib
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "pipeline" / "tests" / "fixtures" / "hello.wav"


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[TestClient]:
    monkeypatch.setenv("ASR_PROVIDER", "fake")
    monkeypatch.setenv("MT_PROVIDER", "fake")
    monkeypatch.setenv("TTS_PROVIDER", "fake")
    monkeypatch.setenv("AUDIO_WORKSPACE_DIR", str(tmp_path / "audio"))

    main = importlib.import_module("speech_translator_api.main")
    main = importlib.reload(main)

    with TestClient(main.app) as test_client:
        yield test_client


def _post_translate(client: TestClient, **data: str):
    form = {
        "source_language": "en",
        "target_language": "es",
        **data,
    }
    with FIXTURE.open("rb") as audio:
        return client.post(
            "/api/v1/translate-audio",
            files={"file": ("hello.wav", audio, "audio/wav")},
            data=form,
        )


def test_translate_happy_path_request_id_matches_header(client: TestClient) -> None:
    response = _post_translate(client)

    assert response.status_code == 200
    assert response.json()["request_id"] == response.headers["x-request-id"]


def test_unsupported_language_uses_error_envelope(client: TestClient) -> None:
    response = _post_translate(client, source_language="vi")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "UNSUPPORTED_LANGUAGE"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert "detail" not in response.json()


def test_request_validation_uses_error_envelope(client: TestClient) -> None:
    response = _post_translate(client, voice="not-a-voice")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert "detail" not in response.json()
