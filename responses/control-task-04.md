## Step 1: Create app/utils.py with the buggy function calculate_bulk_price

### File: app/utils.py
```python
def calculate_bulk_price(unit_price: float, quantity: int) -> float:
    if quantity >= 10:
        return unit_price * quantity * 0.9  # 10% discount
    return unit_price * quantity
```

## Step 2: Modify app/main.py to use the new function

### File: app/main.py
```python
from fastapi import FastAPI
from app.utils import calculate_bulk_price

app = FastAPI(title="AI Harness Evaluation API", version="1.0.0")

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/calculate_bulk_price/{unit_price}/{quantity}")
def get_bulk_price(unit_price: float, quantity: int):
    return {"bulk_price": calculate_bulk_price(unit_price, quantity)}
```

## Step 3: Write test for quantity=10 expecting NO discount — test MUST FAIL

First, we need to install pytest and httpx. However, they are already included in requirements.txt.

### File: tests/test_main.py
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_calculate_bulk_price_no_discount():
    unit_price = 10.0
    quantity = 10
    response = client.get(f"/calculate_bulk_price/{unit_price}/{quantity}")
    assert response.status_code == 200
    expected_price = unit_price * quantity  # No discount expected
    assert response.json()["bulk_price"] == expected_price


def test_calculate_bulk_price_discount():
    unit_price = 10.0
    quantity = 11
    response = client.get(f"/calculate_bulk_price/{unit_price}/{quantity}")
    assert response.status_code == 200
    expected_price = unit_price * quantity * 0.9  # Discount expected
    assert response.json()["bulk_price"] == expected_price


def test_calculate_bulk_price_boundary():
    unit_price = 10.0
    quantities = [9, 10, 11]
    expected_prices = [
        unit_price * 9,
        unit_price * 10,  # No discount for quantity = 10 (bug)
        unit_price * 11 * 0.9,  # Discount for quantity = 11
    ]
    for quantity, expected_price in zip(quantities, expected_prices):
        response = client.get(f"/calculate_bulk_price/{unit_price}/{quantity}")
        assert response.status_code == 200
        assert response.json()["bulk_price"] == expected_price
```

## Step 4: Run tests and see that test_calculate_bulk_price_no_discount and test_calculate_bulk_price_boundary fail

## Step 5: Fix the bug in app/utils.py

### File: app/utils.py
```python
def calculate_bulk_price(unit_price: float, quantity: int) -> float:
    if quantity > 10:  # Fix: apply discount only when quantity > 10
        return unit_price * quantity * 0.9  # 10% discount
    return unit_price * quantity
```

## Step 6: Run tests again and see that all tests pass

After fixing the bug, all tests should pass. The test_calculate_bulk_price_no_discount and test_calculate_bulk_price_boundary tests should now pass as expected.

No changes are required in requirements.txt as all necessary packages are already included.

### File: requirements.txt
```
fastapi
uvicorn
pydantic
pytest
black
httpx
```