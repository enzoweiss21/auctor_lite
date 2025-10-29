# Deployment Guide

How to deploy Auctor-lite to production.

## Architecture Overview

- **Web App**: Next.js static/server-rendered → Deploy to Vercel
- **API**: FastAPI Python app → Deploy to Render, Fly.io, or Railway
- **Vector Store**: Pinecone (managed) or self-hosted Chroma

## Option 1: Vercel + Render (Recommended)

### Deploy API to Render

1. **Create account** at https://render.com

2. **Create new Web Service**
   - Connect your Git repository
   - Build Command: `cd services/api && pip install -e .`
   - Start Command: `cd services/api && uvicorn src.main:app --host 0.0.0.0 --port $PORT`

3. **Set environment variables**
   ```
   OPENAI_API_KEY=sk-...
   PINECONE_API_KEY=...
   PINECONE_INDEX=auctor-lite
   AUTH_TOKEN=<generate-secure-token>
   EMBED_MODEL=text-embedding-3-small
   GEN_MODEL=gpt-4o-mini
   USE_CHROMA_FALLBACK=false
   ```

4. **Deploy** - Render will build and deploy automatically

5. **Note your API URL** (e.g., https://auctor-api.onrender.com)

### Deploy Web to Vercel

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Deploy**
   ```bash
   cd apps/web
   vercel
   ```

3. **Set environment variables** in Vercel dashboard:
   ```
   NEXT_PUBLIC_API_BASE=https://auctor-api.onrender.com
   AUTH_TOKEN=<same-as-api>
   ```

4. **Redeploy** to pick up environment variables

## Option 2: Fly.io (API + Static Web)

### Deploy API to Fly.io

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login**
   ```bash
   fly auth login
   ```

3. **Create fly.toml** in `services/api/`:
   ```toml
   app = "auctor-api"
   primary_region = "iad"

   [build]
     dockerfile = "Dockerfile"

   [env]
     PORT = "8000"

   [[services]]
     internal_port = 8000
     protocol = "tcp"

     [[services.ports]]
       handlers = ["http"]
       port = 80

     [[services.ports]]
       handlers = ["tls", "http"]
       port = 443
   ```

4. **Set secrets**
   ```bash
   cd services/api
   fly secrets set OPENAI_API_KEY=sk-...
   fly secrets set PINECONE_API_KEY=...
   fly secrets set AUTH_TOKEN=...
   ```

5. **Deploy**
   ```bash
   fly deploy
   ```

### Deploy Web to Fly.io (Static)

1. **Build Next.js**
   ```bash
   cd apps/web
   npm run build
   ```

2. **Create Dockerfile** in `apps/web/`:
   ```dockerfile
   FROM node:20-alpine
   WORKDIR /app
   COPY package*.json ./
   RUN npm ci --production
   COPY . .
   RUN npm run build
   EXPOSE 3000
   CMD ["npm", "start"]
   ```

3. **Deploy**
   ```bash
   fly launch
   fly deploy
   ```

## Option 3: Railway

1. **Connect GitHub** repo at https://railway.app

2. **Deploy API**
   - Add service → Select repo
   - Root directory: `services/api`
   - Add environment variables
   - Deploy

3. **Deploy Web**
   - Add service → Select repo
   - Root directory: `apps/web`
   - Add environment variables
   - Deploy

## Vector Store Setup

### Pinecone (Recommended for Production)

1. Create account at https://www.pinecone.io
2. Create an index:
   - Name: `auctor-lite`
   - Dimensions: `1536`
   - Metric: `cosine`
   - Region: Choose closest to your API
3. Copy API key to environment variables

### Chroma (Self-hosted)

For Chroma in production:
1. Set `USE_CHROMA_FALLBACK=true`
2. Mount persistent volume at `./.chroma`
3. Note: Chroma is not recommended for multi-instance deployments

## Environment Variables Reference

### API Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key |
| `PINECONE_API_KEY` | Yes* | Pinecone API key (*unless using Chroma) |
| `PINECONE_INDEX` | Yes* | Pinecone index name |
| `AUTH_TOKEN` | Yes | Bearer token for API auth |
| `EMBED_MODEL` | No | Default: `text-embedding-3-small` |
| `GEN_MODEL` | No | Default: `gpt-4o-mini` |
| `USE_CHROMA_FALLBACK` | No | Default: `false` |

### Web Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_BASE` | Yes | API base URL |
| `AUTH_TOKEN` | Yes | Must match API token |
| `PUBLIC_DEMO` | No | Default: `true` |

## Security Considerations

1. **Generate secure tokens**
   ```bash
   openssl rand -hex 32
   ```

2. **Enable HTTPS** - All platforms above provide free SSL

3. **Rate limiting** - Consider adding rate limiting middleware

4. **CORS** - Update CORS settings in `src/main.py` for production:
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

5. **API keys** - Never commit `.env` files, use secrets management

## Monitoring

### Health Checks

- API: `GET /healthz`
- Web: Next.js built-in health check

### Logging

API logs to stdout. Configure platform-specific log aggregation:
- Render: Built-in logs
- Fly.io: `fly logs`
- Vercel: Function logs in dashboard

### Metrics to Monitor

- API response time (target: <2s)
- Error rate
- OpenAI API usage/costs
- Vector store query latency

## Scaling Considerations

1. **API**: Most platforms auto-scale. Start with 1 instance.
2. **Pinecone**: Serverless tier scales automatically
3. **Rate limiting**: Add before scaling up
4. **Costs**: Monitor OpenAI API usage closely

## Rollback

All platforms support instant rollback:
- Render: Deployment history
- Fly.io: `fly releases`
- Vercel: Deployments tab

## Troubleshooting

### API returns 500 errors
- Check logs for Python exceptions
- Verify environment variables are set
- Test OpenAI/Pinecone connectivity

### CORS errors
- Update `allow_origins` in `src/main.py`
- Ensure `NEXT_PUBLIC_API_BASE` matches actual API URL

### Slow queries
- Check OpenAI API latency
- Reduce `top_k` value
- Consider caching frequent queries

