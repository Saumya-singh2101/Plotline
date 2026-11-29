from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse
from app.schemas.story import (
    StoryCreate,
    StoryUpdate,
    StoryResponse
)
from app.services.story_service import StoryService


router = APIRouter(
    prefix="/stories",
    tags=["Stories"]
)


@router.post(
    "",
    response_model=StoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_story(
    data: StoryCreate,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return StoryService.create_story(
        db, user.user_id, data
    )


@router.get("", response_model=list[StoryResponse])
def get_stories(
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return StoryService.get_stories(
        db, user.user_id
    )


@router.get("/{story_id}", response_model=StoryResponse)
def get_story(
    story_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return StoryService.get_story(
        db, story_id, user.user_id
    )


@router.patch("/{story_id}", response_model=StoryResponse)
def update_story(
    story_id: UUID,
    data: StoryUpdate,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return StoryService.update_story(
        db, story_id, user.user_id, data
    )


@router.delete(
    "/{story_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_story(
    story_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    StoryService.delete_story(
        db, story_id, user.user_id
    )

    return Response(status_code=204)