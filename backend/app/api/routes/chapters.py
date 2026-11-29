from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse
from app.schemas.chapter import (
    ChapterCreate,
    ChapterUpdate,
    ChapterResponse,
    RevisionResponse
)
from app.services.chapter_service import ChapterService


router = APIRouter(tags=["Chapters"])


@router.post(
    "/stories/{story_id}/chapters",
    response_model=ChapterResponse,
    status_code=status.HTTP_201_CREATED
)
def create_chapter(
    story_id: UUID,
    data: ChapterCreate,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return ChapterService.create_chapter(
        db, story_id, user.user_id, data
    )


@router.get(
    "/stories/{story_id}/chapters",
    response_model=list[ChapterResponse]
)
def get_chapters(
    story_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return ChapterService.get_chapters(
        db, story_id, user.user_id
    )


@router.get(
    "/chapters/{chapter_id}",
    response_model=ChapterResponse
)
def get_chapter(
    chapter_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return ChapterService.get_chapter(
        db, chapter_id, user.user_id
    )


@router.patch(
    "/chapters/{chapter_id}",
    response_model=ChapterResponse
)
def update_chapter(
    chapter_id: UUID,
    data: ChapterUpdate,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return ChapterService.update_chapter(
        db, chapter_id, user.user_id, data
    )


@router.delete(
    "/chapters/{chapter_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_chapter(
    chapter_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    ChapterService.delete_chapter(
        db, chapter_id, user.user_id
    )

    return Response(status_code=204)


@router.get(
    "/chapters/{chapter_id}/revisions",
    response_model=list[RevisionResponse]
)
def get_revisions(
    chapter_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):
    return ChapterService.get_revisions(
        db, chapter_id, user.user_id
    )