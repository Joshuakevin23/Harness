from app.db import products_db

def create_product(product: dict):
    products_db.append(product)
    return product
