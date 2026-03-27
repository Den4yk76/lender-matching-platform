from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./lender_matching.db"
    app_name: str = "Lender Matching Platform"
    debug: bool = True

    model_config = {"env_prefix": "LMP_"}


settings = Settings()
