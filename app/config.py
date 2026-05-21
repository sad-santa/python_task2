from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Image Classifier Service"

    database_url: str = "sqlite:///./data/app.sqlite3"

    data_dir: Path = Path("data")
    upload_dir: Path = Path("data/uploads")
    result_dir: Path = Path("data/results")

    max_upload_size_mb: int = 10
    allowed_extensions: set[str] = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

    classifier_top_k: int = 5
    classifier_device: str = "auto"  # auto | cuda | cpu

    worker_sleep_seconds: float = 1.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.result_dir.mkdir(parents=True, exist_ok=True)
    return settings
