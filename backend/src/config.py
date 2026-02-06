from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    BETTER_AUTH_SECRET: str
    GEMINI_API_KEY: str # Added for Gemini API access

    class Config:
        env_file = ".env"

settings = Settings()
print(f"DEBUG: GEMINI_API_KEY loaded: {settings.GEMINI_API_KEY}")
