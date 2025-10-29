"""Agent for generating answers with citations."""
import re
import time

from openai import OpenAI

from src.core.settings import settings
from src.rag.retrieve import retrieve
from src.rag.schema import Answer

client = OpenAI(api_key=settings.openai_api_key)

SYSTEM_PROMPT = """You are an onboarding assistant for a professional-services team.
Answer questions using ONLY the provided sources.
If information is missing, admit it.
Include citations in the form [1], [2], etc. at the end of relevant statements."""


def compose_prompt(question: str, retrieved_chunks: list) -> str:
    """
    Compose the user prompt with numbered sources.
    
    Args:
        question: User's question
        retrieved_chunks: List of RetrievedChunk objects
    
    Returns:
        Formatted prompt string
    """
    sources_text = "Sources:\n"
    for chunk in retrieved_chunks:
        page_info = f", page {chunk.page}" if chunk.page else ""
        sources_text += f"[{chunk.label}] ({chunk.source}{page_info}) {chunk.text}\n\n"
    
    prompt = f"{sources_text}\nQuestion: {question}\n\nProvide a concise answer with citations."
    return prompt


def extract_citations(answer_text: str) -> list[int]:
    """
    Extract citation numbers from answer text.
    
    Args:
        answer_text: Generated answer text
    
    Returns:
        Sorted list of unique citation numbers
    """
    citations = re.findall(r'\[(\d+)\]', answer_text)
    return sorted(set(int(c) for c in citations))


def generate_answer(question: str, top_k: int = None) -> Answer:
    """
    Generate an answer to a question using RAG.
    
    Args:
        question: User's question
        top_k: Number of chunks to retrieve (default from settings)
    
    Returns:
        Answer object with answer text, citations, and latency
    """
    start_time = time.time()
    
    if top_k is None:
        top_k = settings.top_k
    
    # Retrieve relevant chunks
    retrieved_chunks = retrieve(question, top_k)
    
    # Compose prompt
    user_prompt = compose_prompt(question, retrieved_chunks)
    
    # Generate answer with OpenAI
    response = client.chat.completions.create(
        model=settings.gen_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,  # Deterministic
    )
    
    answer_text = response.choices[0].message.content
    citations = extract_citations(answer_text)
    
    latency_ms = int((time.time() - start_time) * 1000)
    
    return Answer(
        answer=answer_text,
        citations=citations,
        latency_ms=latency_ms,
        retrieved_chunks=retrieved_chunks,
    )

