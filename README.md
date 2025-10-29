# Auctor-lite

> A minimal, production-ready AI onboarding assistant with RAG (Retrieval-Augmented Generation)

Auctor-lite ingests PDFs/text documents, builds embeddings, retrieves context, and answers questions with citations.

## 🏗️ Architecture

```
┌────────────────────────────────────────┐
│           Next.js Web (Port 3000)      │
│  ┌──────────────┐  ┌────────────────┐ │
│  │ Onboarding   │  │ DiscoveryBot   │ │
│  │ Agent        │  │ (Requirements/ │ │
│  │ (RAG Chat)   │  │ Risks/Questions│ │
│  └──────────────┘  └────────────────┘ │
└────────────┬───────────────────────────┘
             │ HTTP + Bearer Auth
             ▼
┌────────────────────────────────────────┐
│       FastAPI Server (Port 8000)       │
│  /ingest │ /query │ /discovery/analyze│
└────────────┬───────────────────────────┘
             │
        ┌────┴────┐
        ▼         ▼
┌────────────┐ ┌──────────┐
│  OpenAI    │ │ Pinecone │  Embeddings + Vector Store
│  APIs      │ │ / Chroma │  (or local Chroma fallback)
│(Embeddings,│ └──────────┘
│ GPT-4o-mini│
└────────────┘
```

## 🚀 Quickstart

### Prerequisites
- Node 20+
- Python 3.11+
- OpenAI API key
- Pinecone API key (or use Chroma fallback)

### 1. Clone and Setup

```bash
git clone <repo-url> auctor-lite
cd auctor-lite
```

### 2. API Setup

```bash
cd services/api
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your API keys
```

Start the API:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Web Setup

```bash
cd apps/web
npm install
cp .env.example .env
# Edit .env if needed (default points to localhost:8000)
```

Start the web app:
```bash
npm run dev
```

Visit http://localhost:3000

### 4. Choose Your Tool
- **Onboarding Agent** → `/agent` - RAG chat for Q&A
- **DiscoveryBot** → `/discovery` - Extract requirements/risks

### 5. Try Built-in Samples

Both tools include 2 unique sample files for quick testing:

**Onboarding Agent** (`/agent`):
- Click "Ingest Onboarding Guide" to load customer onboarding procedures
- Click "Ingest Security Policy" to load compliance documentation
- Try 5 example questions with one click
- Download all samples as ZIP

**DiscoveryBot** (`/discovery`):
- Click "Load Kickoff Meeting" to load a meeting transcript
- Click "Load Discovery Notes" to load structured discovery notes
- Download all samples as ZIP

**Sample Files** (2 per agent, 4 total):
- **Onboarding Agent**:
  - `onboarding_guide.txt` - Nimbus Analytics customer onboarding guide
  - `security_policy.txt` - Security & compliance policy
- **DiscoveryBot**:
  - `customer_meeting_transcript_01.txt` - Kickoff call transcript (Acme Corp)
  - `discovery_notes_02.txt` - Discovery meeting notes (Northwind)

### 6. Seed Demo Data (Alternative)

```bash
# From repo root
python scripts/seed_demo.py
```

### 7. Run Evaluation

```bash
API_BASE=http://localhost:8000 python scripts/evaluate.py
```

## 🎯 Features

### 1. Onboarding Agent (RAG Chat)
- Upload PDFs/text documents
- Ask natural language questions
- Get answers with citations
- View source snippets and confidence scores

### 2. DiscoveryBot (Requirements Extractor)
- Upload or paste meeting transcripts/notes
- Automatically extract:
  - **Requirements** with priority (must/should/nice)
  - **Risks** with impact and likelihood ratings
  - **Open Questions** with optional owner/due date
- Export results as JSON
- Copy/download structured data

## 📁 Project Structure

```
auctor-lite/
├── apps/web/              # Next.js frontend
│   ├── app/
│   │   ├── page.tsx      # Landing page
│   │   ├── agent/        # Onboarding Agent (RAG)
│   │   └── discovery/    # DiscoveryBot
│   ├── components/       # React components
│   └── lib/              # Types & utilities
├── services/api/         # FastAPI backend
│   ├── src/
│   │   ├── main.py      # App entry
│   │   ├── routers/     # API routes (ingest, query, discovery)
│   │   └── rag/         # RAG & discovery pipeline
│   └── tests/           # Unit tests
├── scripts/             # Evaluation & seeding
└── .github/workflows/   # CI/CD
```

## 🧪 Testing

### API Tests
```bash
cd services/api
pytest
```

### Web Build
```bash
cd apps/web
npm run build
```

## 🌐 Deployment

### Web (Vercel)
```bash
cd apps/web
vercel
```

### API (Render / Fly.io)

**Render:**
1. Create new Web Service
2. Build: `cd services/api && pip install -e .`
3. Start: `uvicorn src.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables

**Fly.io:**
```bash
cd services/api
fly launch
fly secrets set OPENAI_API_KEY=...
fly deploy
```

## 📊 Evaluation Results

Sample results from `evaluate.py`:

```json
{
  "timestamp": "2025-10-29T12:00:00",
  "avg_latency_ms": 1234,
  "queries": 5,
  "success_rate": 1.0,
  "samples": [
    {
      "question": "What is our PTO policy?",
      "answer": "Employees receive 15 days PTO annually [1]",
      "citations": [1],
      "latency_ms": 1200
    }
  ]
}
```

## 🔐 Security

- Bearer token authentication (set `AUTH_TOKEN` in env)
- 10MB upload limit
- CORS configured for development

## 🛠️ Configuration

### API Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `PINECONE_API_KEY` | Pinecone API key | Required (unless Chroma) |
| `PINECONE_INDEX` | Pinecone index name | `auctor-lite` |
| `EMBED_MODEL` | OpenAI embedding model | `text-embedding-3-small` |
| `GEN_MODEL` | OpenAI chat model | `gpt-4o-mini` |
| `AUTH_TOKEN` | Bearer token | `dev-secret` |
| `USE_CHROMA_FALLBACK` | Use local Chroma instead of Pinecone | `false` |

### Web Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_BASE` | API base URL | `http://localhost:8000` |
| `AUTH_TOKEN` | Bearer token (must match API) | `dev-secret` |
| `PUBLIC_DEMO` | Enable demo mode | `true` |

## 📝 2-Minute Demo Script

### Onboarding Agent Demo
1. **Start services** (API on :8000, Web on :3000)
2. **Go to** http://localhost:3000/agent
3. **Click** "Ingest Onboarding Guide" (right sidebar)
4. **Wait** for confirmation (~5 seconds)
5. **Click** "Ingest Security Policy"
6. **Click** any example question to auto-submit
7. **View** answer with citations and sources

### DiscoveryBot Demo
1. **Go to** http://localhost:3000/discovery
2. **Click** "Load Kickoff Meeting" (right sidebar)
3. **Click** "Analyze Transcript"
4. **Review** extracted requirements, risks, and questions
5. **Click** "Copy JSON" or "Download JSON"

### Manual Upload Demo
1. **Upload a document**: Drag a PDF with company policies
2. **Wait for ingestion**: Should see "Ingested X chunks"
3. **Ask questions**:
   - "What is our PTO policy?"
   - "How do I submit expenses?"
   - "What are our working hours?"
4. **Show citations**: Each answer includes numbered sources
5. **Check latency**: Displayed in UI (typically 1-2s)

## ⚡ Performance

- **Chunking**: ~800 words/chunk, 120-word overlap
- **Embeddings**: Batched for efficiency
- **Retrieval**: Top-5 cosine similarity
- **Answer**: Temperature 0 (deterministic)

## 🤖 DiscoveryBot (Requirements/Risks/Questions Extractor)

### Overview
DiscoveryBot analyzes meeting transcripts and notes to automatically extract:
- **Requirements**: What needs to be built (with priority: must/should/nice)
- **Risks**: Potential issues (with impact & likelihood ratings)
- **Open Questions**: Items needing clarification (with optional owner/due date)

### Usage

#### Via Web UI
1. Go to http://localhost:3000/discovery
2. Choose input method:
   - **Upload**: Drag & drop .txt or .pdf file
   - **Paste**: Copy/paste transcript directly
3. Click "Analyze Transcript"
4. Review results in organized sections
5. Copy JSON or download as file

#### Via API
```bash
# Using text input
curl -X POST http://localhost:8000/discovery/analyze \
  -H "Authorization: Bearer dev-secret" \
  -F "text=We need SSO before launch. Risk: timeline is tight. Question: who owns API keys?"

# Using file upload
curl -X POST http://localhost:8000/discovery/analyze \
  -H "Authorization: Bearer dev-secret" \
  -F "file=@transcript.txt"
```

#### Example Output
```json
{
  "requirements": [
    {
      "text": "SSO integration with Okta",
      "rationale": "Needed before product launch",
      "priority": "must"
    }
  ],
  "risks": [
    {
      "text": "Timeline is very tight",
      "impact": "high",
      "likelihood": "med",
      "mitigation": "Add buffer time and prioritize critical features"
    }
  ],
  "open_questions": [
    {
      "text": "Who owns provisioning API keys?",
      "owner": null,
      "due_date": "2024-11-08"
    }
  ],
  "latency_ms": 3200
}
```

### Sample Transcript
Try DiscoveryBot with this example:

```
We need SSO before launch; Okta preferred. Customer wants Salesforce + Snowflake integration.
Risk: timeline is tight; data quality might be inconsistent. Suggest a staging validation step.
Open question: who owns provisioning API keys? Target date next Friday.
Must-have: SOC2 evidence before kickoff. Nice-to-have: Azure AD later.
```

### Technical Details
- **Model**: GPT-4o-mini with `temperature=0` (deterministic)
- **Format**: Strict JSON output with schema validation
- **Retry Logic**: One automatic retry if JSON parsing fails
- **Max Input**: ~12,000 characters (safe token budget)
- **File Support**: .txt and .pdf files (max 10MB)

## 🔮 Future Enhancements

- [ ] Streaming responses (SSE)
- [ ] Rate limiting
- [ ] Duplicate detection
- [ ] Multi-tenancy
- [ ] Conversation history
- [ ] Advanced chunking strategies
- [ ] DiscoveryBot: Export to Jira/Linear
- [ ] DiscoveryBot: Confidence scores per extraction

## 📄 License

MIT

---

Built with ❤️ using Next.js, FastAPI, OpenAI, and Pinecone

