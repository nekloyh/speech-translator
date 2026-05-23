import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from freezegun import freeze_time

from speech_translator.audio.workspace import AudioStore


@pytest.fixture()
def store(tmp_path: Path) -> AudioStore:
    return AudioStore(str(tmp_path / "audio"), ttl_seconds=60)


def test_put_returns_opaque_id(store: AudioStore):
    ref = store.put(b"hello", 1.0)
    assert ref.id
    assert "/" not in ref.id
    assert ref.duration_seconds == 1.0


def test_get_returns_bytes_when_fresh(store: AudioStore):
    ref = store.put(b"audio-data", 1.0)
    result = store.get(ref.id)
    assert result == b"audio-data"


def test_get_returns_none_after_ttl(store: AudioStore):
    ref = store.put(b"audio", 1.0)
    future = ref.expires_at + timedelta(seconds=1)
    with freeze_time(future):
        assert store.get(ref.id) is None


def test_is_expired_false_when_fresh(store: AudioStore):
    ref = store.put(b"x", 1.0)
    assert not store.is_expired(ref)


def test_is_expired_true_after_ttl(store: AudioStore):
    ref = store.put(b"x", 1.0)
    future = ref.expires_at + timedelta(seconds=1)
    with freeze_time(future):
        assert store.is_expired(ref)


def test_unknown_id_returns_none(store: AudioStore):
    assert store.get("nonexistent-id") is None


async def test_sweep_removes_expired_files(store: AudioStore):
    ref = store.put(b"data", 1.0)
    future = ref.expires_at + timedelta(seconds=1)
    with freeze_time(future):
        await store.sweep()
    # file gone from disk and metadata
    assert store.get(ref.id) is None
    disk_file = Path(store._dir) / ref.id
    assert not disk_file.exists()


async def test_sweep_keeps_fresh_files(store: AudioStore):
    ref = store.put(b"data", 1.0)
    await store.sweep()
    assert store.get(ref.id) == b"data"
