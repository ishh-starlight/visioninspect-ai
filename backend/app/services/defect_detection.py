"""
YOLOv8 defect detection service.
Loads trained weights, performs bounding box detection, and updates inspection status.
"""

from pathlib import Path
from typing import Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.defect import Defect
from app.models.enums import InspectionStatus
from app.models.inspection import Inspection
from app.models.user import User
from app.schemas.inspection import InspectionDetail
from app.services import inspection_service

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "defect_detector.pt"

_yolo_model = None


def get_yolo_model():
    """Lazy load singleton YOLO model."""
    global _yolo_model
    if _yolo_model is None:
        if not MODEL_PATH.exists():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Trained YOLO model weights file not found at {MODEL_PATH}",
            )
        try:
            from ultralytics import YOLO
            _yolo_model = YOLO(str(MODEL_PATH))
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to load YOLO model: {e}",
            )
    return _yolo_model


def parse_class_name(raw_class_name: str) -> Tuple[str, str]:
    """
    Split combined class name '{category}_{defect_type}' on the first underscore.
    Example: 'screw_scratch_neck' -> ('screw', 'scratch_neck')
    """
    parts = raw_class_name.split("_", 1)
    product_category = parts[0]
    defect_type = parts[1] if len(parts) > 1 else raw_class_name
    return product_category, defect_type


def run_prediction(db: Session, inspection_id: int, current_user: User) -> InspectionDetail:
    """Run defect detection inference, record defects, and update inspection status."""
    inspection = db.query(Inspection).filter(Inspection.id == inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inspection not found")

    settings = get_settings()
    image_file = Path(settings.upload_dir) / inspection.image_path
    if not image_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inspection image file not found on disk at {image_file}",
        )

    model = get_yolo_model()
    results = model.predict(source=str(image_file), conf=0.25)[0]

    # Delete existing defects for re-running prediction
    db.query(Defect).filter(Defect.inspection_id == inspection_id).delete()

    created_defects = []
    if results.boxes is not None:
        for box in results.boxes:
            xyxy = box.xyxy[0].tolist()  # [x_min, y_min, x_max, y_max] in pixels
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            raw_name = model.names.get(cls_id, f"class_{cls_id}")
            category, defect_type = parse_class_name(raw_name)

            defect = Defect(
                inspection_id=inspection_id,
                product_category=category,
                defect_type=defect_type,
                raw_class_name=raw_name,
                confidence_score=round(conf, 4),
                bbox_x_min=round(float(xyxy[0]), 2),
                bbox_y_min=round(float(xyxy[1]), 2),
                bbox_x_max=round(float(xyxy[2]), 2),
                bbox_y_max=round(float(xyxy[3]), 2),
            )
            db.add(defect)
            created_defects.append(defect)

    # Status calculation threshold logic:
    # - No detections >= 0.5 -> passed
    # - Detections >= 0.7 -> failed
    # - Detections between 0.5 and 0.7 -> needs_review
    valid_detections = [d for d in created_defects if d.confidence_score >= 0.5]
    if len(valid_detections) == 0:
        inspection.status = InspectionStatus.passed
    elif any(d.confidence_score >= 0.7 for d in valid_detections):
        inspection.status = InspectionStatus.failed
    else:
        inspection.status = InspectionStatus.needs_review

    db.commit()

    return inspection_service.get_inspection(db, inspection_id, current_user)
