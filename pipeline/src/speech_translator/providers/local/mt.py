from __future__ import annotations

from typing import Any

from ...contracts import SupportedLanguage, TranslationResult
from ...errors import ProviderError
from ..openai.mt import build_translation_instructions


class LocalMT:
    provider = "local"

    def __init__(self, settings: object, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client

    @property
    def model(self) -> str:
        return getattr(self._settings, "ollama_model", "")

    def _get_client(self) -> Any:
        if self._client is None:
            try:
                from ollama import AsyncClient
            except ImportError as exc:
                raise ProviderError(
                    "ollama is not installed. Install the `local` optional "
                    "dependency group: `uv sync --extra local`."
                ) from exc

            base_url = getattr(self._settings, "ollama_base_url", "http://localhost:11434")
            self._client = AsyncClient(host=base_url)
        return self._client

    async def translate(
        self,
        text: str,
        source_language: SupportedLanguage,
        target_language: SupportedLanguage,
        style: str,
    ) -> TranslationResult:
        instructions = build_translation_instructions(source_language, target_language, style)
        model = getattr(self._settings, "ollama_model", "qwen3:8b")

        try:
            response = await self._get_client().chat(
                model=model,
                messages=[
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": text},
                ],
            )
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"Local MT (Ollama) failed: {exc}") from exc

        translated = _extract_message_content(response).strip()
        if not translated:
            raise ProviderError("Local MT (Ollama) returned an empty response.")

        return TranslationResult(text=translated, target_language=target_language)


def _extract_message_content(response: Any) -> str:
    if isinstance(response, dict):
        message = response.get("message", {})
        if isinstance(message, dict):
            content = message.get("content", "")
            if isinstance(content, str):
                return content
        return ""

    message = getattr(response, "message", None)
    if message is None:
        return ""
    content = getattr(message, "content", "")
    return content if isinstance(content, str) else ""
