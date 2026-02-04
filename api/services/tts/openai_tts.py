from .base import TTSProvider
from openai import AsyncOpenAI
from core.config import settings

class OpenAI_TTSProvider(TTSProvider):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def synthesize(self, text: str, voice_id: str = "alloy") -> bytes:
        response = await self.client.audio.speech.create(
            model="tts-1",
            voice=voice_id,
            input=text
        )
        # return bytes
        return response.content
