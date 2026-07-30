"""
Defect model — stores AI-detected defect metadata (populated in Milestone 2).
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Defect(Base):
    __tablename__ = "defects"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"), nullable=False, index=True)
    defect_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity_score: Mapped[float] = mapped_column(Float, nullable=True)
    size_score: Mapped[float] = mapped_column(Float, nullable=True)
    location_score: Mapped[float] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    inspection: Mapped["Inspection"] = relationship("Inspection", back_populates="defects")


from app.models.inspection import Inspection  # noqa: E402
