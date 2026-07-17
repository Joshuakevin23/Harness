from pydantic import BaseModel
from html import unescape
import re

class ProductBase(BaseModel):
    name: str

class Product(ProductBase):
    id: str

    class Config:
        schema_extra = {
            "example": {
                "id": "product_1",
                "name": "Example Product"
            }
        }

def sanitize_html(raw_html: str) -> str:
    """Sanitizes HTML by removing tags and converting HTML entities."""
    # Unescape HTML entities
    unescaped = unescape(raw_html)
    # Remove HTML tags
    sanitized = re.sub(r'<.*?>', '', unescaped)
    return sanitized

class ProductCreate(BaseModel):
    id: str
    name: str

    @root_validator(pre=True)
    def sanitize_input(cls, values):
        values['name'] = sanitize_html(values['name'])
        return values

    class Config:
        schema_extra = {
            "example": {
                "id": "product_1",
                "name": "<b>Example</b> Product <script>alert('xss')</script>"
            }
        }
