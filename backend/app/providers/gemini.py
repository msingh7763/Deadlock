"""Small adapter for the current Google Gen AI SDK."""

from __future__ import annotations

from google import genai
from google.genai import types


def create_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def create_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        response_mime_type="application/json",
        temperature=0.1,
    )