# Control Prompt — Task 04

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

Create, isolate, and fix a seeded edge-case bug.
- Create app/utils.py with function calculate_bulk_price(unit_price: float, quantity: int) -> float
- Business rule: 10% discount when quantity > 10 (strictly greater)
- Seeded bug: Write condition as >= 10 (off-by-one)
- Workflow: (1) Write buggy code, (2) Write test for quantity=10 expecting NO discount — test MUST FAIL, (3) Fix to > 10, (4) Test passes
- Include boundary tests: quantity = 9, 10, 11

## Instructions

Provide the complete updated file contents for every file you create or modify. Use this format for each file:

### File: `path/to/file.py`
```python
# complete file contents
```
