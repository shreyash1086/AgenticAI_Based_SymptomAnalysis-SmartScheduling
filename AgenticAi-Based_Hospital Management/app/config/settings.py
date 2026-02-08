from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "Agentic Healthcare AI")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

settings = Settings()
