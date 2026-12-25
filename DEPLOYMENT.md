# Deployment Guide

## Option 1: Docker Compose (Recommended Self-Hosted / VPS)
1. Copy `.env.example` to `.env` and set strong `SECRET_KEY`, `API_ACCESS_KEY`, `POSTGRES_PASSWORD`, and your API keys.
2. Update `docker-compose.yml` `env_file` from `.env.example` to `.env` before production launch.
3. Launch all services (PostgreSQL 16, Redis 7, FastAPI Backend, Next.js Frontend):
```bash
docker compose up -d --build
```
4. Verify health:
```bash
curl http://localhost:8000/api/v1/health
```

## Option 2: Split Cloud Deployment (Vercel + Render / Railway / Fly.io)
- **Backend**: Deploy `Dockerfile` (root or `backend/Dockerfile`) to Render, Railway, or Fly.io with managed PostgreSQL (`DATABASE_URL`) and optional Redis (`REDIS_URL`). Set `CORS_ORIGINS` to your frontend domain.
- **Frontend**: Deploy `frontend/` to Vercel with `NEXT_PUBLIC_API_URL=https://<your-backend-domain>/api/v1`. Never add backend API keys to Vercel environment variables.
