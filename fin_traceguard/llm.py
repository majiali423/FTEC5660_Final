"""LLM and embedding clients."""

import os

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings


def get_api_key() -> str:
    key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError(
            "Set GOOGLE_API_KEY (or GEMINI_API_KEY) in the environment. "
            "See .env.example."
        )
    return key


def build_llm(model: str = "gemini-2.5-flash-lite", temperature: float = 0.0):
    return ChatGoogleGenerativeAI(
        model=model,
        api_key=get_api_key(),
        vertexai=False,
        temperature=temperature,
    )


def build_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=get_api_key(),
        task_type="RETRIEVAL_DOCUMENT",
    )
