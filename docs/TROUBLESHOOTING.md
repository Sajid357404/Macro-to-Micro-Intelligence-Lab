# Troubleshooting Guide

## Frontend Shows "Backend API Unreachable"
- Verify FastAPI is running on port `8000`: `curl http://localhost:8000/api/v1/health`.
- Confirm `NEXT_PUBLIC_API_URL` matches your backend URL (default `http://localhost:8000/api/v1`).
- Check `CORS_ORIGINS` in backend `.env` includes `http://localhost:3000`.

## Dashboard / Macro Terminal Shows "Setup Required"
- This is intentional behavior: the platform never fabricates market quotes or macro data.
- Set `FRED_API_KEY` (free) in `.env`, restart the backend, and click **Sync FRED** on the Macro Terminal.

## Alembic Migration Errors
- Run Alembic from inside `backend/` where `alembic.ini` resides:
```bash
cd backend
alembic upgrade head
```
- Verify `DATABASE_URL` points to a reachable PostgreSQL instance or writable SQLite path.

## 401 Unauthorized on POST/PUT/DELETE
- If `API_ACCESS_KEY` is set in `.env`, include the `X-API-Key: <your-key>` header on write requests.
