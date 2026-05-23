import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ..contracts import AudioRef


class AudioStore:
    def __init__(self, workspace_dir: str, ttl_seconds: int) -> None:
        self._dir = Path(workspace_dir)
        self._ttl = ttl_seconds
        self._meta: dict[str, AudioRef] = {}
        self._dir.mkdir(parents=True, exist_ok=True)

    def put(self, data: bytes, duration_seconds: float) -> AudioRef:
        file_id = str(uuid.uuid4())
        (self._dir / file_id).write_bytes(data)
        ref = AudioRef(
            id=file_id,
            expires_at=datetime.now(UTC) + timedelta(seconds=self._ttl),
            duration_seconds=duration_seconds,
        )
        self._meta[file_id] = ref
        return ref

    def get(self, file_id: str) -> bytes | None:
        ref = self._meta.get(file_id)
        if ref is None:
            return None
        if self.is_expired(ref):
            return None
        path = self._dir / file_id
        return path.read_bytes() if path.exists() else None

    def is_expired(self, ref: AudioRef) -> bool:
        return datetime.now(UTC) >= ref.expires_at

    async def sweep(self) -> None:
        now = datetime.now(UTC)
        expired = [fid for fid, ref in list(self._meta.items()) if now >= ref.expires_at]
        for fid in expired:
            (self._dir / fid).unlink(missing_ok=True)
            self._meta.pop(fid, None)

    async def run_sweeper(self, interval_seconds: int = 300) -> None:
        try:
            while True:
                await asyncio.sleep(interval_seconds)
                await self.sweep()
        except asyncio.CancelledError:
            pass
