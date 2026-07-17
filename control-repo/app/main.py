from fastapi import FastAPI, HTTPException
from app.schemas import Product, ProductCreate
from app.crud import create_product, get_product

app = FastAPI(title="AI Harness Evaluation API", version="1.0.0")

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/products/")
def create_product_endpoint(product: ProductCreate):
    existing_product = get_product(product.id)
    if existing_product:
        raise HTTPException(status_code=400, detail="Product with this ID already exists")
    created_product = create_product(product)
    return created_product
