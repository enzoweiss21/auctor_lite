"""Vector store interface supporting Pinecone and Chroma."""
import hashlib
from typing import Protocol

import chromadb
from chromadb.config import Settings as ChromaSettings

from src.core.settings import settings
from src.rag.schema import Chunk

# Lazy import Pinecone (optional dependency)
try:
    from pinecone import Pinecone, ServerlessSpec
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False


class VectorStore(Protocol):
    """Protocol for vector store implementations."""
    
    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> int:
        """Upsert chunks with embeddings. Returns count."""
        ...
    
    def query(self, embedding: list[float], top_k: int) -> list[tuple[Chunk, float]]:
        """Query for similar chunks. Returns (chunk, score) tuples."""
        ...


class PineconeStore:
    """Pinecone vector store implementation."""
    
    def __init__(self):
        if not PINECONE_AVAILABLE:
            raise ImportError("pinecone-client not installed")
        
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index
        
        # Create index if it doesn't exist
        existing_indexes = [idx.name for idx in self.pc.list_indexes()]
        if self.index_name not in existing_indexes:
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,  # text-embedding-3-small dimension
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1"),
            )
        
        self.index = self.pc.Index(self.index_name)
    
    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> int:
        """Upsert chunks to Pinecone."""
        vectors = []
        for chunk, embedding in zip(chunks, embeddings):
            vectors.append({
                "id": chunk.id,
                "values": embedding,
                "metadata": {
                    "text": chunk.text,
                    "source": chunk.source,
                    "page": chunk.page,
                    **chunk.metadata,
                },
            })
        
        # Batch upsert (Pinecone handles batching internally)
        self.index.upsert(vectors=vectors)
        return len(vectors)
    
    def query(self, embedding: list[float], top_k: int) -> list[tuple[Chunk, float]]:
        """Query Pinecone for similar vectors."""
        results = self.index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True,
        )
        
        chunks = []
        for match in results.matches:
            metadata = match.metadata
            chunk = Chunk(
                id=match.id,
                text=metadata.get("text", ""),
                source=metadata.get("source", ""),
                page=metadata.get("page"),
                metadata={k: v for k, v in metadata.items() 
                         if k not in ["text", "source", "page"]},
            )
            chunks.append((chunk, match.score))
        
        return chunks


class ChromaStore:
    """Chroma vector store implementation (local fallback)."""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="./.chroma",
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name="auctor_lite",
            metadata={"hnsw:space": "cosine"},
        )
    
    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> int:
        """Upsert chunks to Chroma."""
        ids = [chunk.id for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        metadatas = [
            {
                "source": chunk.source,
                "page": str(chunk.page) if chunk.page else "",
                **{k: str(v) for k, v in chunk.metadata.items()},
            }
            for chunk in chunks
        ]
        
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(chunks)
    
    def query(self, embedding: list[float], top_k: int) -> list[tuple[Chunk, float]]:
        """Query Chroma for similar vectors."""
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        
        chunks = []
        for i in range(len(results["ids"][0])):
            chunk_id = results["ids"][0][i]
            text = results["documents"][0][i]
            metadata = results["metadatas"][0][i]
            distance = results["distances"][0][i]
            
            # Convert distance to similarity score (cosine)
            score = 1 - distance
            
            page = metadata.get("page")
            if page and page != "":
                try:
                    page = int(page)
                except (ValueError, TypeError):
                    page = None
            else:
                page = None
            
            chunk = Chunk(
                id=chunk_id,
                text=text,
                source=metadata.get("source", ""),
                page=page,
                metadata={k: v for k, v in metadata.items() 
                         if k not in ["source", "page"]},
            )
            chunks.append((chunk, score))
        
        return chunks


def get_store() -> VectorStore:
    """Get the configured vector store instance."""
    if settings.use_chroma_fallback:
        return ChromaStore()
    else:
        return PineconeStore()

