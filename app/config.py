from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str
    database_url: str
    embedding_model: str = "BAAI/bge-m3"
    vector_db_path: str = str(BASE_DIR / "data" / "vector_db")
    clinic_timezone: str = "Asia/Tbilisi"
    admin_token: str = ""
    lite_mode: bool = False
    load_demo_data: bool = False
    turns_per_minute: int = 15
    turns_per_day: int = 500
    stt_model_ka: str = "OpenVoiceOS/stt_ka_fastconformer_hybrid_large_pc_onnx"
    stt_model_multilingual: str = "nemo-parakeet-tdt-0.6b-v3"
    tts_voice_ka: str = "ka-GE-EkaNeural"
    tts_voice_en: str = "en-US-AvaNeural"
    tts_voice_ru: str = "ru-RU-SvetlanaNeural"
    openai_stt_model: str = "gpt-4o-transcribe"
    openai_tts_model: str = "gpt-4o-mini-tts"
    openai_tts_voice: str = "coral"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Accept the connection string exactly as hosted Postgres providers show it."""
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                value = "postgresql+psycopg://" + value.removeprefix(prefix)
        # Neon's pooled host rejects the time zone startup option, so use its direct host.
        return value.replace("-pooler.", ".", 1)

    @field_validator("vector_db_path")
    @classmethod
    def resolve_vector_db_path(cls, value: str) -> str:
        return str((BASE_DIR / value).resolve())


settings = Settings()
