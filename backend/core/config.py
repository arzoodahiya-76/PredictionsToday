from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    app_name: str = "PredictionsToday"
    app_version: str = "0.1.0"
    app_env: str = "development"

    data_source: str = "Kaggle-Olist"

    raw_data_dir: Path = Path("data/raw")

    processed_data_dir: Path = Path(
        "data/processed"
    )

    postgres_db: str = "predictionstoday_db"

    postgres_user: str = "predictionstoday_user"

    postgres_password: SecretStr = SecretStr("")

    db_host: str = "db"

    db_port: int = 5432

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    @property
    def raw_data_path(self) -> Path:

        return (
            BASE_DIR / self.raw_data_dir
        ).resolve()

    @property
    def processed_data_path(self) -> Path:

        return (
            BASE_DIR / self.processed_data_dir
        ).resolve()


settings = Settings()