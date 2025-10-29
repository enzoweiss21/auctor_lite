"""Discovery analysis for extracting requirements, risks, and open questions."""
import json
import re
import time
from typing import BinaryIO

from openai import OpenAI
from pypdf import PdfReader

from src.core.settings import settings
from src.rag.schema import DiscoveryResult, Requirement, Risk, OpenQuestion

client = OpenAI(api_key=settings.openai_api_key)

SYSTEM_PROMPT = """You are a requirements discovery assistant for professional services teams.
Extract structured items from meeting transcripts and notes.
Return STRICT JSON only, matching the provided schema.
Do not include any prose, code fences, or markdown - only raw JSON."""

MAX_CHARS = 12000  # Safe token budget


def normalize_text(text: str) -> str:
    """Normalize whitespace and truncate to safe length."""
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    # Truncate if too long
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + "..."
    
    return text


def extract_text_from_file(file: BinaryIO, filename: str) -> str:
    """Extract text from uploaded file (txt or pdf)."""
    if filename.lower().endswith('.pdf'):
        reader = PdfReader(file)
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text.strip():
                pages.append(text)
        return ' '.join(pages)
    else:
        # Assume text file
        return file.read().decode('utf-8', errors='ignore')


def build_discovery_prompt(transcript: str) -> str:
    """Build the user prompt for discovery analysis."""
    schema_example = {
        "requirements": [
            {
                "text": "Brief requirement description",
                "rationale": "Why this is needed",
                "priority": "must | should | nice"
            }
        ],
        "risks": [
            {
                "text": "Risk description",
                "impact": "low | med | high",
                "likelihood": "low | med | high",
                "mitigation": "Suggested mitigation"
            }
        ],
        "open_questions": [
            {
                "text": "Question text",
                "owner": "Optional person responsible",
                "due_date": "Optional ISO date YYYY-MM-DD"
            }
        ]
    }
    
    prompt = f"""Analyze the following transcript and extract:

1. Requirements (functional or non-functional needs)
2. Risks (potential issues or blockers)
3. Open Questions (items needing clarification or decision)

Transcript:
{transcript}

Return JSON matching this exact schema:
{json.dumps(schema_example, indent=2)}

Rules:
- priority must be exactly: "must", "should", or "nice"
- impact and likelihood must be exactly: "low", "med", or "high"
- If no items found in a category, return empty array []
- Return ONLY valid JSON, no other text"""
    
    return prompt


def parse_discovery_response(response_text: str) -> dict:
    """Parse and validate the discovery response."""
    # Try to extract JSON if wrapped in markdown
    json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
    if json_match:
        response_text = json_match.group(1)
    
    # Remove any leading/trailing whitespace and code fences
    response_text = response_text.strip()
    response_text = re.sub(r'^```json\s*', '', response_text)
    response_text = re.sub(r'\s*```$', '', response_text)
    
    return json.loads(response_text)


def analyze_transcript(text: str, max_retries: int = 1) -> DiscoveryResult:
    """
    Analyze a transcript to extract requirements, risks, and open questions.
    
    Args:
        text: The transcript text to analyze
        max_retries: Number of retries if JSON parsing fails
    
    Returns:
        DiscoveryResult with extracted items
    """
    start_time = time.time()
    
    # Normalize input
    normalized_text = normalize_text(text)
    
    if not normalized_text:
        raise ValueError("Input text is empty after normalization")
    
    # Build prompt
    user_prompt = build_discovery_prompt(normalized_text)
    
    # Call OpenAI with JSON mode
    for attempt in range(max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=settings.gen_model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0,  # Deterministic
                response_format={"type": "json_object"},
            )
            
            response_text = response.choices[0].message.content
            
            # Parse JSON
            data = parse_discovery_response(response_text)
            
            # Validate and convert to Pydantic models
            requirements = [Requirement(**r) for r in data.get("requirements", [])]
            risks = [Risk(**r) for r in data.get("risks", [])]
            open_questions = [OpenQuestion(**q) for q in data.get("open_questions", [])]
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            return DiscoveryResult(
                requirements=requirements,
                risks=risks,
                open_questions=open_questions,
                latency_ms=latency_ms,
            )
        
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            if attempt < max_retries:
                # Retry once
                continue
            else:
                # Final attempt failed
                raise ValueError(f"Failed to parse valid discovery JSON: {str(e)}")
    
    # Should not reach here
    raise ValueError("Discovery analysis failed")

