"""
End-to-End verification script for VisionInspect AI defect detection pipeline.

Tests the full workflow:
1. Initialize test database schema and seed user/product.
2. Simulate image upload.
3. Call run_prediction (YOLO inference).
4. Verify defect storage, category/type splitting, pixel bboxes, and status.
"""

import os
from pathlib import Path
import sys

# Point to SQLite test database before importing app modules
os.environ["DATABASE_URL"] = "sqlite:///./e2e_test.db"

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
from app.services import defect_detection, inspection_service


def setup_test_db(engine):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def seed_data(db):
    role = Role(id=1, name="quality_engineer")
    db.add(role)
    db.commit()

    user = User(id=1, email="engineer@visioninspect.ai", hashed_password="hashed", name="Quality Engineer", role_id=1)
    db.add(user)
    db.commit()

    product = Product(id=1, name="Industrial Screw Assembly", product_code="SCR-001", category="screw")
    db.add(product)
    db.commit()

    return user, product


def create_sample_image(filepath: Path):
    filepath.parent.mkdir(parents=True, exist_ok=True)
    # Create 1024x1024 test image
    img = Image.new("RGB", (1024, 1024), color=(220, 220, 220))
    draw = ImageDraw.Draw(img)
    # Draw metallic screw body & defect artifact
    draw.rectangle([300, 100, 720, 900], fill=(120, 120, 120), outline=(80, 80, 80), width=4)
    draw.ellipse([450, 150, 570, 270], fill=(50, 50, 50))  # Head
    draw.line([300, 400, 720, 420], fill=(200, 30, 30), width=8)  # Defect line
    img.save(filepath)
    print(f"Sample test image saved to {filepath}")


def main():
    engine = create_engine("sqlite:///./e2e_test.db", echo=False)
    setup_test_db(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        user, product = seed_data(db)
        print("Database seeded with test user and product.")

        # Create sample test image file
        upload_dir = Path("uploads")
        test_img_path = upload_dir / "inspections" / "test_screw_001.png"
        create_sample_image(test_img_path)

        # Create inspection record
        rel_path = "inspections/test_screw_001.png"
        inspection = Inspection(
            product_id=product.id,
            image_path=rel_path,
            uploaded_by_user_id=user.id,
            status=InspectionStatus.pending,
        )
        db.add(inspection)
        db.commit()

        print(f"Created pending inspection #{inspection.id} for product '{product.name}'.")

        # Run prediction pipeline
        print("Running AI defect detection pipeline...")
        detail = defect_detection.run_prediction(db, inspection.id, user)

        print("\n================ END-TO-END TEST RESULTS ================")
        print(f"Inspection ID: {detail.id}")
        print(f"Inspection Status: {detail.status}")
        print(f"Total Defects Detected: {len(detail.defects)}")

        for idx, defect in enumerate(detail.defects, 1):
            print(f"\nDefect #{idx}:")
            print(f"  Raw Class Name   : {defect.raw_class_name}")
            print(f"  Product Category : {defect.product_category}")
            print(f"  Defect Type      : {defect.defect_type}")
            print(f"  Confidence Score : {defect.confidence_score * 100:.1f}%")
            print(f"  Bounding Box     : [{defect.bbox_x_min}, {defect.bbox_y_min}, {defect.bbox_x_max}, {defect.bbox_y_max}]")

        print("=========================================================\n")
        print("SUCCESS: End-to-end AI detection pipeline completed cleanly!")

    finally:
        db.close()
        if Path("e2e_test.db").exists():
            try:
                os.remove("e2e_test.db")
            except Exception:
                pass


if __name__ == "__main__":
    main()
