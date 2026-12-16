from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/pai_academy"
    super_admin_email: str = "super_admin@example.com"
    super_admin_password: str = "change-me"

    class Config:
        env_file = ".env"


settings = Settings()
