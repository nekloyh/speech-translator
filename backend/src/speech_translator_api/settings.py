from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    asr_provider: str = "fake"
    mt_provider: str = "fake"
    tts_provider: str = "fake"

    openai_api_key: str = ""
    openai_transcribe_model: str = "gpt-4o-mini-transcribe"
    openai_translation_model: str = "gpt-5.4-nano"
    openai_tts_model: str = "gpt-4o-mini-tts"
    openai_tts_default_voice: str = ""

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    local_asr_model: str = "large-v3-turbo"
    local_tts_engine: str = ""

    audio_workspace_dir: str = "/tmp/speech-translator-audio"
    audio_ttl_seconds: int = 1800

    cors_allowed_origins: str = "http://localhost:5173"
    max_upload_bytes: int = 26_214_400
    max_audio_duration_seconds: int = 600

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_allowed_origins.split(",")]
