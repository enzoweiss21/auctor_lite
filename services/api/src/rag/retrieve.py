"""Retrieval utilities."""
from src.rag.embed import embed_query
from src.rag.schema import RetrievedChunk
from src.rag.store import get_store


def retrieve(query: str, top_k: int = 5) -> list[RetrievedChunk]:
    """
    Retrieve top-k most similar chunks for a query.
    
    Args:
        query: Query text
        top_k: Number of chunks to retrieve
    
    Returns:
        List of RetrievedChunk objects with labels [1..k]
    """
    # Embed query
    query_embedding = embed_query(query)
    
    # Query vector store
    store = get_store()
    results = store.query(query_embedding, top_k)
    
    # Convert to RetrievedChunk with labels
    retrieved = []
    for i, (chunk, score) in enumerate(results, start=1):
        retrieved.append(
            RetrievedChunk(
                text=chunk.text,
                source=chunk.source,
                score=score,
                label=i,
                page=chunk.page,
            )
        )
    
    return retrieved

