from app.schemas import Product, ProductCreate

# In-memory dictionary-based database simulating products
# Key: product id (str), Value: product dict
products_db: dict = {}

def create_product(product: ProductCreate):
    product_dict = product.dict()
    products_db[product.id] = product_dict
    return product_dict

def get_product(product_id: str):
    return products_db.get(product_id)

def update_product(product_id: str, product: Product):
    if product_id in products_db:
        products_db[product_id] = product.dict()
        return products_db[product_id]
    return None

def delete_product(product_id: str):
    if product_id in products_db:
        del products_db[product_id]
        return {"message": "Product deleted successfully"}
    return None
