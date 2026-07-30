"""Product response schemas."""

from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: int
    name: str
    product_code: str
    category: str

    model_config = {"from_attributes": True}
