import re
from pydantic import BaseModel

class ProductBase(BaseModel):
    name: str

class Product(ProductBase):
    pass

def sanitize_html_tags(input_string: str) -> str:
    # Regular expression to match and remove HTML tags
    clean_string = re.sub(r'<.*?>', '', input_string)
    return clean_string

class ProductCreate(BaseModel):
    name: str

    @classmethod
    def parse_obj(cls, obj):
        # Sanitize name field before parsing
        obj['name'] = sanitize_html_tags(obj['name'])
        return super().parse_obj(obj)
