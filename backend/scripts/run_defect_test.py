"""
Test script to run prediction on images and verify defect detections, bounding box extraction,
category/defect_type splitting, confidence scores, and inspection status calculations.
"""

import os
from pathlib import Path
import sys

os.environ["DATABASE_URL"] = "sqlite:///./e2e_test_defects.db"

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from PIL import Image, ImageDraw
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.defect import Defect
from app.models.inspection import Inspection, InspectionStatus
from app.models.product import Product
from app.models.role import Role
from app.models.user import User
from app.services import defect_detection


def main():
    engine = create_engine("sqlite:///./e2e_test_defects.db", echo=False)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        role = Role(id=1, name="quality_engineer")
        db.add(role)
        db.commit()

        user = User(id=1, email="engineer@visioninspect.ai", hashed_password="hashed", name="Quality Engineer", role_id=1)
        db.add(user)
        db.commit()

        product = Product(id=1, name="Screw Test Batch", product_code="SCR-100", category="screw")
        db.add(product)
        db.commit()

        # Let's test with a 1024x1024 synthetic image
        img_path = Path("uploads/inspections/defect_sample.png")
        img_path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGB", (1024, 1024), color=(180, 180, 180))
        draw = ImageDraw.Draw(img)
        # Draw a screw shape with dark defect scratch on neck
        draw.rectangle([400, 100, 620, 950], fill=(100, 100, 100))
        draw.ellipse([350, 80, 670, 220], fill=(60, 60, 60))
        draw.line([410, 250, 610, 270], fill=(10, 10, 10), width=12) # Scratch neck
        img.save(img_path)

        inspection = Inspection(
            product_id=product.id,
            image_path="inspections/defect_sample.png",
            uploaded_by_user_id=user.id,
            status=InspectionStatus.pending,
        )
        db.add(inspection)
        db.commit()

        print(f"Created inspection #{inspection.id}")
        detail = defect_detection.run_prediction(db, inspection.id, user)

        print("\n================ END-TO-END TEST RESULTS ================")
        print(f"Inspection ID         : {detail.id}")
        print(f"Product Name          : {detail.product.name}")
        print(f"Inspection Status     : {detail.status}")
        print(f"Total Defects Found   : {len(detail.defects)}")

        for i, d in enumerate(detail.defects, 1):
            print(f"\nDefect #{i}:")
            print(f"  Raw Class Name    : {d.raw_class_name}")
            print(f"  Product Category  : {d.product_category}")
            print(f"  Defect Type       : {d.defect_type}")
            print(f"  Confidence Score  : {d.confidence_score * 100:.1f}%")
            print(f"  Bounding Box (px) : [{d.bbox_x_min}, {d.bbox_y_min}, {d.bbox_x_max}, {d.bbox_y_max}]")

        print("=========================================================\n")
        print("End-to-end defect prediction completed successfully!")

    finally:
        db.close()
        if Path("e2e_test_defects.db").exists():
            try:
                os.remove("e2e_test_defects.db")
            except Exception:
                pass


if __name__ == "__main__":
    main()
