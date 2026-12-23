import base64
import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
BOOKS_PATH = BASE_DIR / "data" / "books_with_emotions.csv"
NO_COVER_PATH = BASE_DIR / "assets" / "no-cover-found.jpg"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "semantic-book-recommender-v2")


class ConfigError(RuntimeError):
    """Raised when a required setting is missing."""


def _streamlit_secret(*keys):
    try:
        value = st.secrets
        for key in keys:
            value = value[key]
        return value
    except (KeyError, FileNotFoundError):
        return None


def get_qdrant_settings() -> dict:
    """Read Qdrant settings from the environment, then from Streamlit secrets."""
    url = os.getenv("QDRANT_URL") or _streamlit_secret("qdrant", "URL")
    api_key = os.getenv("QDRANT_API_KEY") or _streamlit_secret("qdrant", "API_KEY")
    if not url:
        raise ConfigError("Set QDRANT_URL or the [qdrant] URL Streamlit secret.")
    return {"url": url, "api_key": api_key}


def get_google_credentials() -> dict:
    """Read the service account from the environment, then from Streamlit secrets."""
    encoded = os.getenv("GOOGLE_CREDENTIALS_B64")
    if encoded:
        return json.loads(base64.b64decode(encoded))
    credentials = _streamlit_secret("google")
    if not credentials:
        raise ConfigError("Set GOOGLE_CREDENTIALS_B64 or the [google] Streamlit secret.")
    return dict(credentials)
