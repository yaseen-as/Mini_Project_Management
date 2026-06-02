from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg2://pms:pms@localhost:5432/pms"

    secret_key: str = "dev-secret-change-me"
    access_token_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"

    cors_origins: str = "http://localhost:3000"

    seed_admin_email: str = "admin@example.com"
    seed_admin_password: str = "admin123"
    seed_dev_email: str = "dev@example.com"
    seed_dev_password: str = "dev12345"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
