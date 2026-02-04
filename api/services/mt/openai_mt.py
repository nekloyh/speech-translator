from .base import MTProvider
from openai import AsyncOpenAI
from core.config import settings

class OpenAI_MTProvider(MTProvider):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def translate(self, text: str, source_lang: str, target_lang: str, tone: str = "casual") -> str:
        system_prompt = f"""
        You are a professional translator.
        Translate the following text from {source_lang} to {target_lang}.
        Tone: {tone}.
        Ensure the translation is natural and accurate. 
        Return ONLY the translated text, no explanations.
        """
        
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
