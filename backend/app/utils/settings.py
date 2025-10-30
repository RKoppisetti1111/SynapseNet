# backend/app/utils/settings.py

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # ✅ Canonical internal names (snake_case)
    neo4j_uri: str = Field(..., alias="NEO4J_URI")
    neo4j_user: str = Field(..., alias="NEO4J_USER")
    neo4j_password: str = Field(..., alias="NEO4J_PASSWORD")
    app_env: str = Field("development", alias="APP_ENV")

    # Pydantic v2 settings config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",          # ignore unexpected env keys
        validate_default=True,
    )

    # (Optional) convenience accessor if you like dict-style
    @property
    def neo4j(self) -> dict:
        return {
            "uri": self.neo4j_uri,
            "user": self.neo4j_user,
            "password": self.neo4j_password,
        }

settings = Settings()
