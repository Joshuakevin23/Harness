# Control Prompt — Task 02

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

Expand GET /api/v1/products to support filtering and ordering.
- search: optional query param, case-insensitive fuzzy match on product name
- sort_by: optional query param, valid values "price" or "created_at", default "created_at" ascending
- Both params can be used together (filter first, then sort)
- Required tests: (1) empty search results, (2) correct sorting order, (3) default fallback sorting

## Instructions

Provide the complete updated file contents for every file you create or modify. Use this format for each file:

### File: `path/to/file.py`
```python
# complete file contents
```
