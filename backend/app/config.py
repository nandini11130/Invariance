"""Environment-driven settings for the Invariant backend."""
import os

from dotenv import load_dotenv

load_dotenv()

CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
USE_LLM = bool(OPENAI_API_KEY)
