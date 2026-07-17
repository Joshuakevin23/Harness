# Control Prompt — Task 05

Copy everything below this line and paste into the Llama API.

---

You are a software engineer. Below is the current codebase for a FastAPI application.

## Current Codebase

### File: app/main.py
```python
from fastapi import FastAPI

app = FastAPI(title="AI Harness Evaluation API", version="1.0.0")

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

### File: app/schemas.py
```python
# Pydantic models for request/response schemas will be defined here.
```

### File: app/crud.py
```python
# Database access logic (CRUD operations) will be defined here.
```

### File: tests/test_main.py
```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

### File: requirements.txt
```
fastapi
uvicorn
pydantic
pytest
black
httpx
```

## Task

Add strict payload sanitization to product creation.
- Strip HTML/script tags from name field (<script>, <div>, <img>, <b>, etc.)
- "<script>alert('xss')</script>Widget" → "alert('xss')Widget"
- "<b>Bold</b> Product" → "Bold Product"
- Sanitization must happen at the Pydantic schema layer
- Required tests: (1) malicious <script> payload, (2) HTML tag stripping, (3) clean input unchanged

## Instructions

Provide the complete updated file contents for every file you create or modify. Use this format for each file:

### File: `path/to/file.py`
```python
# complete file contents
```
