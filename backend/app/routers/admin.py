"""
Admin routes — restricted to factory supervisors and admins.
"""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import User
from app.schemas.auth import UserListResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=List[UserListResponse])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["factory_supervisor", "admin"])),
):
    """List all registered users (supervisor/admin only)."""
    users = db.query(User).options(joinedload(User.role)).order_by(User.created_at.desc()).all()
    return [
        UserListResponse(
            id=u.id,
            name=u.name,
            email=u.email,
            role=u.role.name,
            created_at=u.created_at,
        )
        for u in users
    ]
