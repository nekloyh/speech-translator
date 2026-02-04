from abc import ABC, abstractmethod

class TTSProvider(ABC):
    @abstractmethod
    async def synthesize(self, text: str, voice_id: str = "alloy") -> bytes:
        """
        Synthesize text to audio.
        :param text: Text to synthesize
        :param voice_id: Voice ID (default: 'alloy' for OpenAI)
        :return: Audio bytes (usually mp3)
        """
        pass
