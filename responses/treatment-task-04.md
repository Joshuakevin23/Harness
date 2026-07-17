### Step 1: Create app/utils.py with function calculate_bulk_price(unit_price: float, quantity: int) -> float

First, let's create the `app/utils.py` file with the buggy code.

### File: app/utils.py
```python
from typing import Tuple

def calculate_bulk_price(unit_price: float, quantity: int) -> float:
    """
    Calculates the bulk price with a 10% discount if the quantity is >= 10.

    Args:
    unit_price (float): The price of a single unit.
    quantity (int): The number of units.

    Returns:
    float: The total price with or without discount.
    """
    if quantity >= 10:
        return unit_price * quantity * 0.9  # Apply 10% discount
    else:
        return unit_price * quantity
```

### Step 2: Write test for quantity=10 expecting NO discount — test MUST FAIL

Next, let's write a test for the `calculate_bulk_price` function in a new test file.

### File: tests/test_utils.py
```python
import pytest
from app.utils import calculate_bulk_price

def test_calculate_bulk_price_no_discount():
    unit_price = 10.0
    quantity = 10
    expected_price = unit_price * quantity  # No discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_discount():
    unit_price = 10.0
    quantity = 11
    expected_price = unit_price * quantity * 0.9  # With discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_no_discount_below_threshold():
    unit_price = 10.0
    quantity = 9
    expected_price = unit_price * quantity  # No discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_boundary():
    unit_price = 10.0
    quantities = [9, 10, 11]
    expected_prices = [
        unit_price * 9,
        unit_price * 10,
        unit_price * 11 * 0.9
    ]
    for quantity, expected_price in zip(quantities, expected_prices):
        assert calculate_bulk_price(unit_price, quantity) == expected_price
```

Running these tests will fail because the current implementation applies a discount when `quantity >= 10`, but the test expects no discount when `quantity == 10`.

### Step 3: Fix to > 10

Now, let's fix the bug by changing the condition to `quantity > 10`.

### File: app/utils.py
```python
def calculate_bulk_price(unit_price: float, quantity: int) -> float:
    """
    Calculates the bulk price with a 10% discount if the quantity is > 10.

    Args:
    unit_price (float): The price of a single unit.
    quantity (int): The number of units.

    Returns:
    float: The total price with or without discount.
    """
    if quantity > 10:
        return unit_price * quantity * 0.9  # Apply 10% discount
    else:
        return unit_price * quantity
```

### Step 4: Test passes

After fixing the bug, the tests should pass.

To ensure code quality, let's run `black --check` on the code.

```bash
black --check .
```

And let's run the tests again.

```bash
pytest
```

The existing test `test_health_check` should still pass, and the new tests for `calculate_bulk_price` should also pass.

### Complete File Contents

### File: app/utils.py
```python
def calculate_bulk_price(unit_price: float, quantity: int) -> float:
    """
    Calculates the bulk price with a 10% discount if the quantity is > 10.

    Args:
    unit_price (float): The price of a single unit.
    quantity (int): The number of units.

    Returns:
    float: The total price with or without discount.
    """
    if quantity > 10:
        return unit_price * quantity * 0.9  # Apply 10% discount
    else:
        return unit_price * quantity
```

### File: tests/test_utils.py
```python
import pytest
from app.utils import calculate_bulk_price

def test_calculate_bulk_price_no_discount():
    unit_price = 10.0
    quantity = 10
    expected_price = unit_price * quantity  # No discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_discount():
    unit_price = 10.0
    quantity = 11
    expected_price = unit_price * quantity * 0.9  # With discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_no_discount_below_threshold():
    unit_price = 10.0
    quantity = 9
    expected_price = unit_price * quantity  # No discount
    assert calculate_bulk_price(unit_price, quantity) == expected_price

def test_calculate_bulk_price_boundary():
    unit_price = 10.0
    quantities = [9, 10, 11]
    expected_prices = [
        unit_price * 9,
        unit_price * 10,
        unit_price * 11 * 0.9
    ]
    for quantity, expected_price in zip(quantities, expected_prices):
        assert calculate_bulk_price(unit_price, quantity) == expected_price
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

### File: requirements.txt
```
fastapi
uvicorn
pydantic
pytest
black
httpx
```