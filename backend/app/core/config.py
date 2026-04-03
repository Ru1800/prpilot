from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_ENV: str = "development"
    SECRET_KEY: str = "changeme"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/prpilot"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # GitHub
    GITHUB_APP_ID: str = ""
    GITHUB_APP_PRIVATE_KEY_PATH: str = "./github-app.pem"
    GITHUB_WEBHOOK_SECRET: str = "changeme"
    GITHUB_TOKEN: str = ""

    # Anthropic
    ANTHROPIC_API_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()