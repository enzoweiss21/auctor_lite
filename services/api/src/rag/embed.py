"""Embedding utilities using OpenAI."""
from openai import OpenAI

from src.core.settings import settings

client = OpenAI(api_key=settings.openai_api_key)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Embed multiple texts using OpenAI embeddings.
    
    Args:
        texts: List of texts to embed
    
    Returns:
        List of embedding vectors
    """
    if not texts:
        return []
    
    response = client.embeddings.create(
        model=settings.embed_model,
        input=texts,
    )
    
    return [item.embedding for item in response.data]


def embed_query(query: str) -> list[float]:
    """
    Embed a single query string.
    
    Args:
        query: Query text to embed
    
    Returns:
        Embedding vector
    """
    return embed_texts([query])[0]

