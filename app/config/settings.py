from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    KOTAK_API_KEY: str
    KOTAK_API_SECRET: str
    KOTAK_CONSUMER_KEY: str
    MOBILE_NUMBER: str
    PASSWORD: str
    MPIN: str

    class Config:
        env_file = ".env"

settings = Settings()