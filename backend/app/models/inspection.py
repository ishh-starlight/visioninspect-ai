"""
Inspection model — represents a single image upload awaiting or after AI review.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import InspectionStatus, inspection_status_pg_enum

# Re-export for callers that import from this module
__all__ = ["Inspection", "InspectionStatus"]


class Inspection(Base):
    __tablename__ = "inspections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    uploaded_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    status: Mapped[InspectionStatus] = mapped_column(
        inspection_status_pg_enum,
        default=InspectionStatus.pending,
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    product: Mapped["Product"] = relationship("Product", back_populates="inspections")
    uploaded_by: Mapped["User"] = relationship("User", back_populates="inspections")
    defects: Mapped[list["Defect"]] = relationship("Defect", back_populates="inspection", cascade="all, delete-orphan")


from app.models.defect import Defect  # noqa: E402
from app.models.product import Product  # noqa: E402
from app.models.user import User  # noqa: E402
