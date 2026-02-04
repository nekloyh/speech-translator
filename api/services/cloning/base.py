from abc import ABC, abstractmethod
from typing import BinaryIO, Optional

class VoiceCloningProvider(ABC):
    @abstractmethod
    async def clone_and_speak(self, text: str, sample_file: BinaryIO) -> bytes:
        """
        Clone voice from sample_file and speak text.
        :param text: Text to speak
        :param sample_file: Audio file containing the voice to clone
        :return: Audio bytes
        """
        pass
