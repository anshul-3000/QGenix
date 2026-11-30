from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = 'GrowGuide AI'
    backend_host: str = '0.0.0.0'
    backend_port: int = 8000
    front_end_origin: str = Field(
        default='http://localhost:3000',
        validation_alias=AliasChoices('FRONTEND_ORIGIN', 'FRONT_END_ORIGIN'),
    )
    max_upload_files: int = 5
    max_file_size_mb: int = 10
    temp_storage_path: str = 'tmp'
    gemini_api_key: str = ''
    gemini_model: str = 'gemini-3.8-flash'
    gemini_timeout_seconds: int = Field(default=30, ge=1, le=120)
    enable_ai_generation: bool = True
    question_similarity_threshold: float = Field(default=0.85, ge=0, le=1)
    min_question_quality_score: int = Field(default=7, ge=0, le=10)
    max_regeneration_attempts: int = Field(default=3, ge=1)
    enable_semantic_duplicate_check: bool = True
    enable_ai_quality_review: bool = False
    question_generation_batch_size: int = Field(default=20, ge=1, le=200)
    max_questions_per_request: int = Field(default=200, ge=1, le=200)
    enable_bulk_generation: bool = True
    enable_pdf_export: bool = True
    pdf_export_max_questions: int = Field(default=200, ge=1, le=200)

    model_config = SettingsConfigDict(env_file='.env', env_prefix='', case_sensitive=False)

    @property
    def temp_storage_dir(self) -> Path:
        return Path(self.temp_storage_path)


@lru_cache
def get_settings() -> Settings:
    return Settings()
