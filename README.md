# Macro-to-Micro Intelligence Lab

> **Understand the market. Understand the evidence. Become your own analyst.**

An institutional-style macroeconomic, market microstructure, probability forecasting, and trading education web platform built specifically for discretionary traders focusing on **XAUUSD (Gold)** and **NAS100 (Nasdaq-100)**.

## Core Design Philosophy

- **Zero Fabricated Market Data**: When an API key is not configured, the platform renders an honest **Setup State** instead of fake prices, fake dealer gamma, or synthetic live quotes.
- **UTC Internally, Asia/Dhaka by Default**: All database timestamps are stored in UTC and converted at the display layer to `Asia/Dhaka` (configurable in Settings). Event occurrence time is strictly separated from publication time.
- **Strict Market Structure Integrity**: Clearly distinguishes **XAUUSD (OTC Spot)** from **COMEX GC Futures**, and **NAS100 Cash Index / CFDs / ETFs** from **CME NQ Futures**.
- **Immutable Probability Forecasting**: Separate Bayesian models for Event Outcomes, XAUUSD, and NAS100. Every probability distribution sums to **100.00%**, refuses to invent numbers when evidence is insufficient, marks unvalidated models `EXPERIMENTAL`, and versions every update immutably.
- **Independent Analyst Education**: Features a 3-Level AI Trading Academy (Simple / Professional / Analyst Thinking) and **HIDE AI CONCLUSION**, grading your reasoning quality before unlocking the AI comparison.

## Modules Included (16 Complete Pages)

1. Market Intelligence Dashboard (`/`)
2. Macro Intelligence Terminal (`/macro`)
3. Economic Calendar & Official News Terminal (`/calendar`)
4. News Probability Forecasting Engine (`/forecasting`)
5. XAUUSD Intelligence Terminal (`/xauusd`)
6. NAS100 Intelligence Terminal (`/nas100`)
7. Microstructure & Order Flow Terminal (`/microstructure`)
8. Cross-Market Analysis Engine (`/cross-market`)
9. Positioning & Derivatives Intelligence (`/positioning`)
10. Historical Research & Backtesting Lab (`/backtesting`)
11. AI Research Assistant (`/assistant`)
12. AI Trading Academy (`/academy`)
13. Personal Research Journal (`/journal`)
14. Forecast Accuracy & Model Performance (`/performance`)
15. Data Sources & System Health (`/sources`)
16. Application Settings (`/settings`)

## Quick Start (Local Development)

### 1. Configure Environment Variables
```bash
cp .env.example .env
# Edit .env and add your own FRED_API_KEY, GEMINI_API_KEY, TWELVE_DATA_API_KEY, etc.
```

### 2. Start the Backend (FastAPI + SQLAlchemy + Alembic)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```
Interactive API docs will be available at `http://localhost:8000/docs`.

### 3. Start the Frontend (Next.js + React + TypeScript + Tailwind)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

### 4. Run with Docker Compose (PostgreSQL + Redis + Backend + Frontend)
```bash
docker compose up --build
```

### 5. Run Automated Tests
```bash
cd backend
PYTHONPATH=. pytest -v tests/
```

## Exact Instructions to Upload to GitHub

1. Create a new empty repository on GitHub named `macro-micro-intelligence-lab` (do **not** initialize with README/license so there are no merge conflicts).
2. Extract `macro-micro-intelligence-lab.zip` and open a terminal inside `macro-micro-intelligence-lab/`.
3. Verify `.env` is **not** present (only `.env.example` should be committed):
```bash
git init
git add .
git status   # Confirm no .env, no .db, no node_modules, no .venv
git commit -m "Initial commit: Macro-to-Micro Intelligence Lab"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/macro-micro-intelligence-lab.git
git push -u origin main
```

## Documentation Index

- [Installation Guide](docs/INSTALLATION.md)
- [API Setup & Credentials Guide](docs/API_SETUP.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Data Sources & Licensing](docs/DATA_SOURCES.md)
- [Forecasting & Calibration Methodology](docs/FORECASTING_METHODOLOGY.md)
- [Backtesting & Event-Study Guide](docs/BACKTESTING_GUIDE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
