from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

# Define a sample in-memory database
class Product(BaseModel):
    id: int
    name: str

products_db = [
    Product(id=1, name="Product 1"),
    Product(id=2, name="Product 2"),
]
