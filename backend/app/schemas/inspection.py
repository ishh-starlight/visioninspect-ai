"""Inspection request/response schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.schemas.auth import UserResponse
from app.schemas.product import ProductResponse


class InspectionCreate(BaseModel):
    product_id: int


class DefectResponse(BaseModel):
    id: int
    defect_type: str
    product_category: Optional[str] = None
    raw_class_name: Optional[str] = None
    bbox_x_min: Optional[float] = None
    bbox_y_min: Optional[float] = None
    bbox_x_max: Optional[float] = None
    bbox_y_max: Optional[float] = None
    severity_score: Optional[float] = None
    size_score: Optional[float] = None
    location_score: Optional[float] = None
    confidence_score: Optional[float] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class InspectionSummary(BaseModel):
    id: int
    product_id: int
    product_name: str
    image_url: str
    status: str
    uploaded_by_user_id: int
    uploaded_by_name: str
    created_at: datetime
    defect_count: Optional[int] = 0
    defect_summary: Optional[str] = None



class InspectionDetail(BaseModel):
    id: int
    product: ProductResponse
    image_url: str
    status: str
    uploaded_by: UserResponse
    defects: List[DefectResponse]
    created_at: datetime
