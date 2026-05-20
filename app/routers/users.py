from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.schemas import UserPublic

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserPublic)
def read_me(user: Annotated[UserPublic, Depends(get_current_user)]) -> UserPublic:
    return user


@router.get("/{user_id}", response_model=UserPublic)
def read_user(
    user_id: int,
    user: Annotated[UserPublic, Depends(get_current_user)],
) -> UserPublic:
    if user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return user
