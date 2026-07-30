"""
Database seeding — default roles and sample products.
"""

from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.role import Role

DEFAULT_ROLES = ["quality_engineer", "factory_supervisor", "admin"]

DEFAULT_PRODUCTS = [
    {"name": "Screw Head", "product_code": "MVTEC-SCREW", "category": "metal_nut"},
    {"name": "Metal Nut", "product_code": "MVTEC-NUT", "category": "metal_nut"},
    {"name": "Transistor", "product_code": "MVTEC-TRANSISTOR", "category": "transistor"},
    {"name": "Pill Capsule", "product_code": "MVTEC-PILL", "category": "pill"},
    {"name": "Toothbrush", "product_code": "MVTEC-TOOTHBRUSH", "category": "toothbrush"},
    {"name": "Zipper", "product_code": "MVTEC-ZIPPER", "category": "zipper"},
    {"name": "Tile Surface", "product_code": "MVTEC-TILE", "category": "tile"},
    {"name": "Leather Patch", "product_code": "MVTEC-LEATHER", "category": "leather"},
    {"name": "Carpet Sample", "product_code": "MVTEC-CARPET", "category": "carpet"},
    {"name": "Grid Cable", "product_code": "MVTEC-CABLE", "category": "cable"},
    {"name": "Capsule End", "product_code": "MVTEC-CAPSULE", "category": "capsule"},
    {"name": "Hazelnut", "product_code": "MVTEC-HAZELNUT", "category": "hazelnut"},
    {"name": "Wood Surface", "product_code": "MVTEC-WOOD", "category": "wood"},
    {"name": "Bottle", "product_code": "MVTEC-BOTTLE", "category": "bottle"},
    {"name": "Grid Pattern", "product_code": "MVTEC-GRID", "category": "grid"},
]


def seed_roles(db: Session) -> None:
    """Insert default RBAC roles if they do not exist."""
    for role_name in DEFAULT_ROLES:
        if not db.query(Role).filter(Role.name == role_name).first():
            db.add(Role(name=role_name))
    db.commit()


def seed_products(db: Session) -> None:
    """Insert MVTec AD category products if they do not exist."""
    for product_data in DEFAULT_PRODUCTS:
        if not db.query(Product).filter(Product.product_code == product_data["product_code"]).first():
            db.add(Product(**product_data))
    db.commit()
