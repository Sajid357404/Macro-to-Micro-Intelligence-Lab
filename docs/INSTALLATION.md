# Installation Guide

## Prerequisites
- **Python 3.11+**
- **Node.js 18.18+ or 20 LTS** and **npm 9+**
- **Git**
- Optional for containerized deployment: **Docker** and **Docker Compose v2**

## Step 1: Extract & Configure Environment
```bash
unzip macro-micro-intelligence-lab.zip
cd macro-micro-intelligence-lab
cp .env.example .env
```
Open `.env` and populate any API keys you have (see `docs/API_SETUP.md`). The app runs immediately even without keys by displaying clear Setup States.

## Step 2: Backend Setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Step 3: Run Database Migrations
```bash
# Default uses local SQLite (sqlite:///./macro_micro_lab.db).
# For PostgreSQL, set DATABASE_URL in .env before running:
alembic upgrade head
```

## Step 4: Start Backend Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Step 5: Frontend Setup & Launch
In a second terminal:
```bash
cd frontend
npm install
npm run typecheck
npm run dev
```
Visit `http://localhost:3000`.
