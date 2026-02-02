from abc import ABC, abstractmethod
from typing import BinaryIO

class ASRProvider(ABC):
    @abstractmethod
    async def transcribe(self, file: BinaryIO, filename: str) -> str:
        """
        Transcribe audio file to text.
        :param file: Binary file-like object
        :param filename: Name of the file (for format detection)
        :return: Transcribed text
        """
        pass
