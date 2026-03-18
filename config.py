from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    AUTH_SERVICE: str
    MAIN_SERVICE: str
    FRONTEND_URL: str

    class Config:
        env_file = ".env"


settings = Settings()
