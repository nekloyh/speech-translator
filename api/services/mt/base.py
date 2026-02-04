from abc import ABC, abstractmethod

class MTProvider(ABC):
    @abstractmethod
    async def translate(self, text: str, source_lang: str, target_lang: str, tone: str = "casual") -> str:
        """
        Translate text from source_lang to target_lang.
        :param text: Text to translate
        :param source_lang: Source language code (e.g. 'en')
        :param target_lang: Target language code (e.g. 'vi')
        :param tone: Tone of translation (e.g. 'casual', 'formal')
        :return: Translated text
        """
        pass
