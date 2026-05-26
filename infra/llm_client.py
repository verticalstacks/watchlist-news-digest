"""OpenAI client setup. Returns None if no API key."""
import os

from dotenv import load_dotenv
from openai import OpenAI

DEFAULT_MODEL = "gpt-4o-mini"


def get_client() -> OpenAI | None:
    load_dotenv()
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    return OpenAI(api_key=key)


def get_model() -> str:
    return os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
