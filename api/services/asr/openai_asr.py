from .base import ASRProvider
from openai import AsyncOpenAI
from core.config import settings
from typing import BinaryIO

class OpenAIWhisperProvider(ASRProvider):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def transcribe(self, file: BinaryIO, filename: str) -> str:
        # OpenAI API requires a tuple (filename, file_object) for uploads
        # We need to make sure 'file' is at the beginning
        if hasattr(file, 'seek'):
            file.seek(0)
            
        transcription = await self.client.audio.transcriptions.create(
            model="whisper-1", 
            file=(filename, file)
        )
        return transcription.text
