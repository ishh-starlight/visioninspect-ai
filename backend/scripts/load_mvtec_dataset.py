#!/usr/bin/env python3
"""
Load MVTec AD dataset images into the inspections table as sample data.

The MVTec Anomaly Detection dataset requires registration and manual download:
https://www.mvtec.com/company/research/datasets/mvtec-ad

After downloading, extract the archive so categories appear under:
    data/mvtec_ad/<category>/test/good/*.png
    data/mvtec_ad/<category>/test/defective/*/*.png

Usage:
    cd backend
    python scripts/load_mvtec_dataset.py [--limit 5] [--user-email engineer@example.com]
"""

import argparse
import random
import shutil
import sys
import uuid
from pathlib import Path

# Allow running from backend/ directory
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.inspection import Inspection, InspectionStatus
from app.models.product import Product
from app.models.role import Role
from app.models.user import User
from app.services.seed_service import seed_products, seed_roles

# Map MVTec AD folder names to product codes in seed data
CATEGORY_TO_PRODUCT_CODE = {
    "bottle": "MVTEC-BOTTLE",
    "cable": "MVTEC-CABLE",
    "capsule": "MVTEC-CAPSULE",
    "carpet": "MVTEC-CARPET",
    "grid": "MVTEC-GRID",
    "hazelnut": "MVTEC-HAZELNUT",
    "leather": "MVTEC-LEATHER",
    "metal_nut": "MVTEC-NUT",
    "pill": "MVTEC-PILL",
    "screw": "MVTEC-SCREW",
    "tile": "MVTEC-TILE",
    "toothbrush": "MVTEC-TOOTHBRUSH",
    "transistor": "MVTEC-TRANSISTOR",
    "wood": "MVTEC-WOOD",
    "zipper": "MVTEC-ZIPPER",
}


def find_dataset_root() -> Path:
    """Locate data/mvtec_ad relative to project root."""
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir.parent.parent / "data" / "mvtec_ad",
        script_dir.parent / "data" / "mvtec_ad",
        Path("data/mvtec_ad"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


def collect_sample_images(dataset_root: Path, limit: int) -> list[tuple[Path, str, InspectionStatus]]:
    """
    Gather a mix of good (passed) and defective (failed) test images.

    Returns list of (source_path, category, status).
    """
    samples: list[tuple[Path, str, InspectionStatus]] = []

    for category_dir in sorted(dataset_root.iterdir()):
        if not category_dir.is_dir():
            continue
        category = category_dir.name
        test_dir = category_dir / "test"
        if not test_dir.exists():
            continue

        good_dir = test_dir / "good"
        if good_dir.exists():
            for img in sorted(good_dir.glob("*")):
                if img.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}:
                    samples.append((img, category, InspectionStatus.passed))
                    break

        for defect_dir in sorted(test_dir.iterdir()):
            if defect_dir.name == "good" or not defect_dir.is_dir():
                continue
            for img in sorted(defect_dir.glob("*")):
                if img.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}:
                    samples.append((img, category, InspectionStatus.failed))
                    break

        if len(samples) >= limit:
            break

    random.shuffle(samples)
    return samples[:limit]


def get_or_create_seed_user(db: Session, email: str) -> User:
    """Ensure a demo user exists for attributing seeded inspections."""
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user

    role = db.query(Role).filter(Role.name == "quality_engineer").first()
    if not role:
        seed_roles(db)
        role = db.query(Role).filter(Role.name == "quality_engineer").first()

    user = User(
        name="MVTec Seed User",
        email=email,
        hashed_password=get_password_hash("seedpassword123"),
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def copy_image_to_uploads(source: Path, settings) -> str:
    """Copy dataset image into backend uploads folder."""
    upload_root = Path(settings.upload_dir)
    upload_root.mkdir(parents=True, exist_ok=True)
    relative = Path("inspections") / "mvtec" / f"{uuid.uuid4().hex}{source.suffix.lower()}"
    dest = upload_root / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    return str(relative).replace("\\", "/")


def seed_inspections(db: Session, samples: list, user: User) -> int:
    """Insert inspection records for collected MVTec images."""
    settings = get_settings()
    created = 0

    for source_path, category, status in samples:
        product_code = CATEGORY_TO_PRODUCT_CODE.get(category)
        if not product_code:
            print(f"  Skipping unknown category: {category}")
            continue

        product = db.query(Product).filter(Product.product_code == product_code).first()
        if not product:
            print(f"  Product not found for {category}, run app startup to seed products")
            continue

        image_path = copy_image_to_uploads(source_path, settings)
        inspection = Inspection(
            product_id=product.id,
            image_path=image_path,
            uploaded_by_user_id=user.id,
            status=status,
        )
        db.add(inspection)
        created += 1
        print(f"  + {category} ({status.value}): {source_path.name}")

    db.commit()
    return created


def main():
    parser = argparse.ArgumentParser(description="Seed inspections from MVTec AD dataset")
    parser.add_argument("--limit", type=int, default=10, help="Max number of sample images to import")
    parser.add_argument("--user-email", default="mvtec.seed@visioninspect.local", help="User to attribute uploads to")
    parser.add_argument("--dataset-path", type=str, default=None, help="Override path to mvtec_ad folder")
    args = parser.parse_args()

    dataset_root = Path(args.dataset_path) if args.dataset_path else find_dataset_root()
    print(f"MVTec AD dataset path: {dataset_root}")

    if not dataset_root.exists():
        print("\nDataset folder not found.")
        print("Download MVTec AD from: https://www.mvtec.com/company/research/datasets/mvtec-ad")
        print(f"Extract to: {dataset_root}")
        sys.exit(1)

    samples = collect_sample_images(dataset_root, args.limit)
    if not samples:
        print("No images found. Ensure dataset is extracted with test/good and test/defective folders.")
        sys.exit(1)

    db = SessionLocal()
    try:
        seed_roles(db)
        seed_products(db)
        user = get_or_create_seed_user(db, args.user_email)
        print(f"\nSeeding {len(samples)} inspections for user: {user.email}")
        count = seed_inspections(db, samples, user)
        print(f"\nDone. Created {count} inspection records.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
