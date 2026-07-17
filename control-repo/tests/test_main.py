from fastapi.testclient import TestClient
from app.main import app
from app.schemas import ProductCreate

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_product_clean_input():
    product = ProductCreate(id="product_1", name="Example Product")
    response = client.post("/products/", json=product.dict())
    assert response.status_code == 200
    assert response.json() == {"id": "product_1", "name": "Example Product"}

def test_create_product_malicious_input():
    product = ProductCreate(id="product_1", name="<script>alert('xss')</script>Widget")
    response = client.post("/products/", json=product.dict())
    assert response.status_code == 200
    assert response.json() == {"id": "product_1", "name": "alert('xss')Widget"}

def test_create_product_html_tags():
    product = ProductCreate(id="product_1", name="<b>Bold</b> Product <i>Italic</i>")
    response = client.post("/products/", json=product.dict())
    assert response.status_code == 200
    assert response.json() == {"id": "product_1", "name": "Bold Product Italic"}

def test_create_product_duplicate_id():
    product = ProductCreate(id="product_1", name="Example Product")
    client.post("/products/", json=product.dict())
    response = client.post("/products/", json=product.dict())
    assert response.status_code == 400
    assert response.json()["detail"] == "Product with this ID already exists"
