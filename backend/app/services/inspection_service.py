"""
Image upload validation, storage, and inspection CRUD operations.
"""

import os
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import get_settings
from app.models.inspection import Inspection, InspectionStatus
from app.models.product import Product
from app.models.user import User
from app.schemas.inspection import InspectionDetail, InspectionSummary


def _validate_image(file: UploadFile, content: bytes) -> None:
    """Ensure file extension and size are within allowed limits."""
    settings = get_settings()
    filename = file.filename or ""
    ext = Path(filename).suffix.lstrip(".").lower()
    if ext not in settings.allowed_extension_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type '.{ext}'. Allowed: {settings.allowed_extensions}",
        )
    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum size of {settings.max_upload_size_mb}MB",
        )


def _save_image(content: bytes, original_filename: str) -> str:
    """
    Persist image to local uploads directory.

    Returns relative path suitable for DB storage; structured for future S3 swap.
    """
    settings = get_settings()
    upload_root = Path(settings.upload_dir)
    upload_root.mkdir(parents=True, exist_ok=True)

    ext = Path(original_filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    relative_path = Path("inspections") / unique_name
    full_path = upload_root / relative_path
    full_path.parent.mkdir(parents=True, exist_ok=True)

    with open(full_path, "wb") as f:
        f.write(content)

    return str(relative_path).replace("\\", "/")


def build_image_url(image_path: str) -> str:
    """Build publicly accessible URL for a stored image."""
    settings = get_settings()
    return f"{settings.api_base_url.rstrip('/')}/uploads/{image_path.lstrip('/')}"


def create_inspection(
    db: Session,
    user: User,
    product_id: int,
    file: UploadFile,
    content: bytes,
) -> Inspection:
    """Validate, store image, and create a pending inspection record."""
    _validate_image(file, content)

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    image_path = _save_image(content, file.filename or "image.jpg")
    inspection = Inspection(
        product_id=product_id,
        image_path=image_path,
        uploaded_by_user_id=user.id,
        status=InspectionStatus.pending,
    )
    db.add(inspection)
    db.commit()
    inspection = (
        db.query(Inspection)
        .options(joinedload(Inspection.product), joinedload(Inspection.uploaded_by), selectinload(Inspection.defects))
        .filter(Inspection.id == inspection.id)
        .first()
    )
    return inspection


def list_inspections(
    db: Session,
    current_user: User,
    status_filter: Optional[str] = None,
    product_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> List[InspectionSummary]:
    """
    List inspections with optional filters.

    Quality engineers see only their uploads; supervisors/admins see all.
    """
    query = (
        db.query(Inspection)
        .options(joinedload(Inspection.product), joinedload(Inspection.uploaded_by), selectinload(Inspection.defects))
        .order_by(Inspection.created_at.desc())
    )

    role_name = current_user.role.name
    if role_name == "quality_engineer":
        query = query.filter(Inspection.uploaded_by_user_id == current_user.id)
    elif user_id is not None:
        query = query.filter(Inspection.uploaded_by_user_id == user_id)

    if status_filter:
        try:
            status_enum = InspectionStatus(status_filter)
            query = query.filter(Inspection.status == status_enum)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid status. Use pending, passed, or failed",
            ) from exc

    if product_id is not None:
        query = query.filter(Inspection.product_id == product_id)

    inspections = query.all()
    return [_to_summary(i) for i in inspections]


def get_inspection(db: Session, inspection_id: int, current_user: User) -> InspectionDetail:
    """Fetch a single inspection with related product, user, and defects."""
    inspection = (
        db.query(Inspection)
        .options(
            joinedload(Inspection.product),
            joinedload(Inspection.uploaded_by).joinedload(User.role),
            joinedload(Inspection.defects),
        )
        .filter(Inspection.id == inspection_id)
        .first()
    )
    if not inspection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inspection not found")

    role_name = current_user.role.name
    if role_name == "quality_engineer" and inspection.uploaded_by_user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this inspection")

    from app.schemas.auth import UserResponse
    from app.schemas.inspection import DefectResponse
    from app.schemas.product import ProductResponse

    return InspectionDetail(
        id=inspection.id,
        product=ProductResponse.model_validate(inspection.product),
        image_url=build_image_url(inspection.image_path),
        status=inspection.status.value,
        uploaded_by=UserResponse(
            id=inspection.uploaded_by.id,
            name=inspection.uploaded_by.name,
            email=inspection.uploaded_by.email,
            role=inspection.uploaded_by.role.name,
            created_at=inspection.uploaded_by.created_at,
        ),
        defects=[DefectResponse.model_validate(d) for d in inspection.defects],
        created_at=inspection.created_at,
    )


def _to_summary(inspection: Inspection) -> InspectionSummary:
    defects = getattr(inspection, "defects", []) or []
    count = len(defects)
    summary_text = None
    if count > 0:
        first = defects[0]
        cat = (first.product_category or "Product").replace("_", " ").title()
        dtype = (first.defect_type or "Defect").replace("_", " ").title()
        conf_pct = round((first.confidence_score or 0) * 100)
        summary_text = f"{count} defect{'s' if count > 1 else ''} found ({cat}: {dtype}, Conf {conf_pct}%)"

    return InspectionSummary(
        id=inspection.id,
        product_id=inspection.product_id,
        product_name=inspection.product.name,
        image_url=build_image_url(inspection.image_path),
        status=inspection.status.value,
        uploaded_by_user_id=inspection.uploaded_by_user_id,
        uploaded_by_name=inspection.uploaded_by.name,
        created_at=inspection.created_at,
        defect_count=count,
        defect_summary=summary_text,
    )
