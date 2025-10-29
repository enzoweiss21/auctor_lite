# Quick Start Guide

Get Auctor-lite running in 5 minutes.

## Prerequisites

- Python 3.11+
- Node.js 20+
- OpenAI API key
- (Optional) Pinecone API key, or use local Chroma

## Step 1: Set up the API

```bash
cd services/api

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# (Optional) Use local Chroma instead of Pinecone
# Set USE_CHROMA_FALLBACK=true in .env
```

## Step 2: Start the API

```bash
# From services/api with venv activated
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Verify: http://localhost:8000/healthz should return `{"ok": true}`

## Step 3: Set up the Web App

Open a new terminal:

```bash
cd apps/web

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Defaults should work for local development

# Start dev server
npm run dev
```

Visit: http://localhost:3000

## Step 4: Test It Out

### Option A: Use the UI

1. Open http://localhost:3000
2. Upload a PDF or text file
3. Ask questions about the content

### Option B: Seed demo data

```bash
# From repo root
python scripts/seed_demo.py
```

Then ask questions like:
- "What is our PTO policy?"
- "How do I submit expense reports?"

## Step 5: Run Evaluation

```bash
# Make sure you've seeded demo data first
API_BASE=http://localhost:8000 python scripts/evaluate.py
```

This will generate `eval_report.json` with performance metrics.

## Troubleshooting

### API won't start
- Check that port 8000 is not in use
- Verify your `.env` file has valid API keys
- Check Python version: `python --version` (should be 3.11+)

### Web app won't build
- Delete `node_modules` and `package-lock.json`, then `npm install` again
- Check Node version: `node --version` (should be 20+)

### Upload fails
- Check API logs for errors
- Verify AUTH_TOKEN matches between API and web `.env` files
- Ensure file is PDF or TXT and under 10MB

### Query returns errors
- Make sure you've uploaded documents first
- Check that vector store is configured (Pinecone or Chroma)
- Verify OpenAI API key is valid

## Next Steps

- Read the full [README.md](README.md) for deployment instructions
- Run tests: `cd services/api && pytest`
- Customize chunking parameters in `services/api/src/core/settings.py`
- Add your own documents and build your knowledge base!

