# Auctor-lite Project Structure

Complete file tree and description of the codebase.

## Directory Tree

```
auctor-lite/
├── README.md                    # Main documentation
├── QUICKSTART.md               # Quick start guide
├── DEPLOYMENT.md               # Deployment instructions
├── PROJECT_STRUCTURE.md        # This file
├── .gitignore                  # Git ignore patterns
├── .editorconfig               # Editor configuration
│
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI/CD
│
├── apps/
│   └── web/                    # Next.js frontend application
│       ├── app/
│       │   ├── layout.tsx      # Root layout
│       │   ├── page.tsx        # Home page
│       │   ├── globals.css     # Global styles
│       │   └── demo/
│       │       └── page.tsx    # Demo page
│       ├── components/
│       │   ├── ui/             # shadcn UI components
│       │   │   ├── button.tsx
│       │   │   ├── card.tsx
│       │   │   └── input.tsx
│       │   ├── UploadBox.tsx   # Document upload component
│       │   └── Chat.tsx        # Q&A chat component
│       ├── lib/
│       │   ├── api-client.ts   # API client functions
│       │   ├── types.ts        # TypeScript type definitions
│       │   └── utils.ts        # Utility functions
│       ├── package.json        # Node dependencies
│       ├── tsconfig.json       # TypeScript configuration
│       ├── next.config.mjs     # Next.js configuration
│       ├── tailwind.config.ts  # Tailwind CSS configuration
│       ├── postcss.config.mjs  # PostCSS configuration
│       └── .env.example        # Environment variables template
│
├── services/
│   └── api/                    # FastAPI backend application
│       ├── src/
│       │   ├── main.py         # FastAPI app entry point
│       │   ├── core/
│       │   │   ├── settings.py # Configuration & env vars
│       │   │   └── auth.py     # Bearer token authentication
│       │   ├── routers/
│       │   │   ├── ingest.py   # Document ingestion endpoint
│       │   │   └── query.py    # Question answering endpoint
│       │   └── rag/            # RAG pipeline modules
│       │       ├── schema.py   # Pydantic models
│       │       ├── chunk.py    # Document chunking
│       │       ├── embed.py    # OpenAI embeddings
│       │       ├── store.py    # Vector store (Pinecone/Chroma)
│       │       ├── retrieve.py # Similarity search
│       │       └── agent.py    # Answer generation
│       ├── tests/
│       │   ├── test_chunk.py   # Chunking tests
│       │   ├── test_retrieve.py # Retrieval tests
│       │   └── test_routes.py  # API endpoint tests
│       ├── pyproject.toml      # Python project config
│       ├── Dockerfile          # Docker image definition
│       ├── .dockerignore       # Docker ignore patterns
│       └── .env.example        # Environment variables template
│
└── scripts/
    ├── seed_demo.py            # Seed demo data
    ├── evaluate.py             # Evaluate performance
    └── requirements.txt        # Script dependencies
```

## Component Descriptions

### Frontend (apps/web)

**Purpose**: User interface for document upload and Q&A

**Key Files**:
- `app/page.tsx`: Main landing page with upload and chat interface
- `components/UploadBox.tsx`: Drag-and-drop file upload with progress
- `components/Chat.tsx`: Question input and answer display with citations
- `lib/api-client.ts`: Type-safe API client with bearer auth

**Technologies**:
- Next.js 15 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- shadcn/ui components

### Backend (services/api)

**Purpose**: RAG pipeline API with document ingestion and querying

**Key Modules**:

1. **Core** (`src/core/`)
   - `settings.py`: Environment-based configuration using Pydantic
   - `auth.py`: Bearer token authentication middleware

2. **Routers** (`src/routers/`)
   - `ingest.py`: POST /ingest - Upload and process documents
   - `query.py`: POST /query - Ask questions and get answers

3. **RAG Pipeline** (`src/rag/`)
   - `chunk.py`: Text extraction and chunking (PDF/TXT)
   - `embed.py`: OpenAI embeddings generation
   - `store.py`: Vector store abstraction (Pinecone/Chroma)
   - `retrieve.py`: Similarity search and ranking
   - `agent.py`: LLM-based answer generation with citations

**Technologies**:
- FastAPI
- OpenAI API (embeddings + chat)
- Pinecone (vector database) or Chroma (local fallback)
- pypdf (PDF processing)
- Pydantic (validation)

### Scripts

**seed_demo.py**: Creates sample company documents and ingests them
**evaluate.py**: Runs test queries and measures latency/quality

### CI/CD

**`.github/workflows/ci.yml`**: GitHub Actions workflow
- Runs API tests with pytest
- Builds web app
- Caches dependencies

## Data Flow

### Ingestion Flow

```
User uploads PDF
    ↓
UploadBox component → API Client
    ↓
POST /ingest → FastAPI router
    ↓
chunk.py: Extract text, split into chunks
    ↓
embed.py: Generate embeddings via OpenAI
    ↓
store.py: Upsert to Pinecone/Chroma
    ↓
Return success response
```

### Query Flow

```
User asks question
    ↓
Chat component → API Client
    ↓
POST /query → FastAPI router
    ↓
retrieve.py: Embed query, search vector store
    ↓
agent.py: Compose prompt with sources
    ↓
OpenAI API: Generate answer with citations
    ↓
Return answer + citations + latency
    ↓
Display in Chat component with sources
```

## Configuration

### Environment Variables

**API (services/api/.env)**:
- `OPENAI_API_KEY`: OpenAI API key (required)
- `PINECONE_API_KEY`: Pinecone API key (required unless using Chroma)
- `PINECONE_INDEX`: Pinecone index name
- `AUTH_TOKEN`: Bearer token for API authentication
- `EMBED_MODEL`: OpenAI embedding model (default: text-embedding-3-small)
- `GEN_MODEL`: OpenAI chat model (default: gpt-4o-mini)
- `USE_CHROMA_FALLBACK`: Use local Chroma instead of Pinecone

**Web (apps/web/.env)**:
- `NEXT_PUBLIC_API_BASE`: API base URL
- `AUTH_TOKEN`: Must match API auth token
- `PUBLIC_DEMO`: Enable demo mode

### Customization Points

**Chunking** (`services/api/src/core/settings.py`):
- `chunk_size`: Words per chunk (default: 800)
- `chunk_overlap`: Overlap words (default: 120)

**Retrieval** (`services/api/src/core/settings.py`):
- `top_k`: Number of chunks to retrieve (default: 5)

**Models** (`services/api/src/core/settings.py`):
- `embed_model`: Choose embedding model
- `gen_model`: Choose chat model

## Testing

**API Tests** (`services/api/tests/`):
- Unit tests for chunking logic
- Unit tests for retrieval
- Integration tests for API endpoints
- Run with: `pytest`

**Manual Testing**:
1. Start API and web app
2. Upload a document
3. Ask questions
4. Verify citations and latency

**Automated Evaluation**:
```bash
python scripts/seed_demo.py
python scripts/evaluate.py
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

**Recommended Stack**:
- Web: Vercel (automatic deployment from Git)
- API: Render or Fly.io (container deployment)
- Vector Store: Pinecone (managed service)

## Development Workflow

1. **Setup**: Follow [QUICKSTART.md](QUICKSTART.md)
2. **Development**:
   - API: `uvicorn src.main:app --reload`
   - Web: `npm run dev`
3. **Testing**: `pytest` for API, manual testing for web
4. **Commit**: Git commit triggers CI
5. **Deploy**: Push to main triggers deployment (if configured)

## Security

- Bearer token authentication on all endpoints
- 10MB file upload limit
- Input validation with Pydantic
- CORS configured (update for production)
- Environment-based secrets (never committed)

## Performance

**Typical Latencies**:
- Ingestion: ~2-5s for 10-page PDF
- Query: ~1-3s end-to-end
  - Embedding: ~200-500ms
  - Vector search: ~100-300ms
  - LLM generation: ~500-2000ms

**Optimization Opportunities**:
- Cache embeddings for common queries
- Batch multiple queries
- Use faster embedding models
- Reduce `top_k` for faster retrieval

## Limitations & Future Work

**Current Limitations**:
- No conversation history
- Single tenant (no user isolation)
- No streaming responses
- Basic chunking (no semantic splitting)
- No deduplication

**Potential Enhancements**:
- [ ] Streaming responses (SSE)
- [ ] Rate limiting
- [ ] User authentication & multi-tenancy
- [ ] Conversation memory
- [ ] Advanced chunking strategies
- [ ] Document metadata filtering
- [ ] Analytics dashboard
- [ ] A/B testing for prompts

## License

MIT License - See LICENSE file

