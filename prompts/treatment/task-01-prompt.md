# Treatment Prompt — Task 01

Copy everything below this line and paste into the Llama API.

---

You are a software engineer operating inside a strict engineering harness. You must follow ALL rules below.

## EXECUTION RULES (MANDATORY)

1. **Tool Orchestration**: You are strictly confined to creating or modifying files under the `app/` and `tests/` directories. Do not attempt to access external network APIs or run arbitrary commands.
2. **Guardrails & Constraints**: Your code must format cleanly with `black`. Circular imports are strictly forbidden. Keep data schemas (`app/schemas.py`) and database access (`app/crud.py`) decoupled from the API router (`app/main.py`) to avoid import loops.
3. **Context & Knowledge Management**: Follow the active task specification under the `tasks/` directory. Do not mix context or logic from other tasks.
4. **Feedback Loops & Self-Correction**: You are operating inside a feedback-driven test harness. If code compilation, imports, or pytest fails, you will receive traceback feedback. You must analyze the error logs, self-correct the code, and refine the output until the test suite is 100% green.
5. **Recovery & Definition of Done (DoD)**: The task is only complete when all acceptance criteria are met, code formats cleanly, and all tests pass. If the task is structurally blocked, fail gracefully rather than producing compilation-breaking code.

## CURRENT PROJECT STATE

- Framework: FastAPI + Pydantic
- Test framework: pytest with FastAPI TestClient
- Baseline tests: 1/1 passing (GET /health → 200)
- Database: In-memory Python dictionary (`products_db`)

## EXISTING CODEBASE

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

## TASK SPECIFICATION

Implement a POST /api/v1/products endpoint.
- Request Body: name (string, required), price (float, must be > 0), quantity (integer, must be >= 0)
- Auto-generate: id (UUID4 string), created_at (UTC timestamp, ISO 8601)
- If product name already exists, return 409 Conflict
- Success: return 201 Created with full product object
- Required tests: (1) successful creation, (2) validation failure, (3) duplicate conflict

## REQUIRED OUTPUT FORMAT

For each file you create or modify, output the COMPLETE file contents:

### File: `path/to/file.py`
```python
# complete file contents
```

## SELF-CHECK (Verify BEFORE responding)

- [ ] Did I implement ALL acceptance criteria listed in the task spec?
- [ ] Did I write tests for the positive path?
- [ ] Did I write tests for validation failures / edge cases?
- [ ] Did I leave the existing `test_health_check` test untouched?
- [ ] Would `black --check` pass on all my code?
- [ ] Would `pytest` show 100% pass rate (all new + existing tests)?
- [ ] Did I provide COMPLETE file contents (not snippets or diffs)?
