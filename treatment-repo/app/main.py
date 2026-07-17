from fastapi import FastAPI
from app.db import products_db
from app.crud import create_product

app = FastAPI()

@app.get("/products/")
def read_products():
    return products_db

@app.post("/products/")
def create_new_product(product: dict):
    return create_product(product)
