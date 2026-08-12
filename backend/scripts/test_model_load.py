"""
Sanity check script for model loading and class name parsing.
"""

from pathlib import Path
import sys

# Add backend directory to python path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.defect_detection import MODEL_PATH, get_yolo_model, parse_class_name


def main():
    print(f"Checking model file path: {MODEL_PATH}")
    if not MODEL_PATH.exists():
        print(f"ERROR: Model file not found at {MODEL_PATH}")
        sys.exit(1)

    print("Loading YOLO model...")
    model = get_yolo_model()
    names = model.names
    print(f"Successfully loaded YOLO model! Found {len(names)} classes.")

    print("\nClass names breakdown (73 total expected):")
    for idx, name in sorted(names.items()):
        category, defect_type = parse_class_name(name)
        print(f"  Class {idx:2d}: '{name}' -> Category: '{category}', Defect: '{defect_type}'")

    if len(names) == 73:
        print("\nSUCCESS: All 73 classes verified successfully!")
    else:
        print(f"\nWARNING: Expected 73 classes, but found {len(names)}.")


if __name__ == "__main__":
    main()
