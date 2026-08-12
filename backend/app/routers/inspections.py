"""
Inspection upload and listing endpoints.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.inspection import InspectionDetail, InspectionSummary
from app.services import inspection_service

router = APIRouter(prefix="/inspections", tags=["Inspections"])


@router.post("/upload", response_model=InspectionSummary, status_code=201)
async def upload_inspection(
    product_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a single product image and create a pending inspection."""
    content = await file.read()
    inspection = inspection_service.create_inspection(db, current_user, product_id, file, content)
    return inspection_service._to_summary(inspection)


@router.post("/upload-batch", response_model=List[InspectionSummary], status_code=201)
async def upload_batch(
    product_id: int = Form(...),
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload multiple images for the same product in one request."""
    results = []
    for file in files:
        content = await file.read()
        inspection = inspection_service.create_inspection(db, current_user, product_id, file, content)
        results.append(inspection_service._to_summary(inspection))
    return results


@router.get("", response_model=List[InspectionSummary])
def list_inspections(
    status: Optional[str] = None,
    product_id: Optional[int] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List inspections with optional filters. Engineers see only their own."""
    return inspection_service.list_inspections(db, current_user, status, product_id, user_id)


@router.get("/{inspection_id}", response_model=InspectionDetail)
def get_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full inspection detail including image URL and defects."""
    return inspection_service.get_inspection(db, inspection_id, current_user)


@router.post("/{inspection_id}/predict", response_model=InspectionDetail)
def predict_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run AI defect detection on an uploaded inspection image."""
    from app.services import defect_detection
    return defect_detection.run_prediction(db, inspection_id, current_user)
