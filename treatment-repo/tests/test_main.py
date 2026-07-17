from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_read_products():
    response = client.get("/products/")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_create_product():
    product = {"id": 3, "name": "Product 3"}
    response = client.post("/products/", json=product)
    assert response.status_code == 200
    assert response.json() == product
