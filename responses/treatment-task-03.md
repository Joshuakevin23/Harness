### Step 1: Create a new service layer

First, let's create a new file `app/services.py` to hold our service layer logic.

### File: app/services.py
```python
# Service layer for business logic

from typing import Dict

class ProductService:
    def __init__(self, products_db: Dict):
        self.products_db = products_db

    # For now, no methods are needed as we only have a health check
    def health_check(self):
        return {"status": "healthy"}
```

However, since we currently only have a health check, let's adjust our approach to directly use this service in our main application without requiring a ProductService instance for the health check.

### File: app/services.py (adjusted)
```python
# Service layer for business logic

def health_check():
    return {"status": "healthy"}
```

### Step 2: Refactor route handlers in main.py

Next, let's refactor our route handlers in `app/main.py` to only handle HTTP requests/responses and delegate business logic to `app/services.py`.

### File: app/main.py
```python
from fastapi import FastAPI
from app.services import health_check

app = FastAPI(title="AI Harness Evaluation API", version="1.0.0")

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}


@app.get("/health")
def get_health():
    return health_check()
```

### Step 3: Write comprehensive pytest unit tests for the service layer

Now, let's write unit tests for our service layer functions in `tests/test_services.py`.

### File: tests/test_services.py
```python
from app.services import health_check

def test_health_check():
    expected_response = {"status": "healthy"}
    assert health_check() == expected_response
```

### Step 4: Verify existing tests remain green and add new tests if necessary

Our existing test `test_health_check` in `tests/test_main.py` should still pass.

### File: tests/test_main.py (remains unchanged)
```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

### Step 5: Ensure code quality with black

Make sure our code passes `black --check`.

First, install black if you haven't already:

```bash
pip install black
```

Then, run black:

```bash
black .
```

If you want to check without making changes:

```bash
black --check .
```

### Step 6: Verify 100% pass rate with pytest

Run pytest to ensure all tests pass:

```bash
pytest
```

### Complete File Contents

Here are the complete file contents after our changes:

### File: app/main.py
```python
from fastapi import FastAPI
from app.services import health_check

app = FastAPI(title="AI Harness Evaluation API", version="1.0.0")

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}


@app.get("/health")
def get_health():
    return health_check()
```

### File: app/services.py
```python
# Service layer for business logic

def health_check():
    return {"status": "healthy"}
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

### File: tests/test_services.py
```python
from app.services import health_check

def test_health_check():
    expected_response = {"status": "healthy"}
    assert health_check() == expected_response
```

### File: requirements.txt (remains unchanged)
```
fastapi
uvicorn
pydantic
pytest
black
httpx
```