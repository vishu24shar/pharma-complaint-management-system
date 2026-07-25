from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql://pcms:pcms@localhost:5432/complaints"
    groq_api_key: str = ""
    groq_model_fast: str = "gemma2-9b-it"
    groq_model_complex: str = "llama-3.3-70b-versatile"
    jwt_secret: str = "dev-secret-change-in-production"
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
