# AI Harness Evaluation API

A lightweight FastAPI service used as the base codebase for an empirical AI evaluation experiment.

## Setup

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Running Tests

```bash
pytest -v
```

## Running the Server

```bash
uvicorn app.main:app --reload
```

## Endpoints

- `GET /health` — Health check (returns `{"status": "healthy"}`)
