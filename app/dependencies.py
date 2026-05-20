import os
from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException, status

from app.schemas import UserPublic
from app.storage import TaskStorage

_storage = TaskStorage()


def get_storage() -> TaskStorage:
    return _storage


def get_current_user(
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header(default=None, alias="X-User-Role"),
) -> UserPublic:
    if x_user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    x_user_id = x_user_id.strip()
    if not x_user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    try:
        uid = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    role = (x_user_role or "user").strip() or "user"
    return UserPublic(id=uid, role=role)


def require_admin(user: Annotated[UserPublic, Depends(get_current_user)]) -> UserPublic:
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    return user
