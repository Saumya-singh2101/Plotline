from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.chapter import Chapter
from app.schemas.chapter import ChapterCreate, ChapterUpdate
from app.repositories.chapter_repository import ChapterRepository
from app.services.story_service import StoryService


class ChapterService:

    @staticmethod
    def create_chapter(
        db: Session,
        story_id: UUID,
        user_id: UUID,
        data: ChapterCreate
    ):
        StoryService.get_story(db, story_id, user_id)

        chapter = Chapter(
            story_id=story_id,
            **data.model_dump()
        )

        try:
            return ChapterRepository.create(db, chapter)

        except IntegrityError as exc:
            db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise HTTPException(
                    status_code=409,
                    detail="Chapter number already exists in this story"
                )

            raise

    @staticmethod
    def get_chapters(
        db: Session,
        story_id: UUID,
        user_id: UUID
    ):
        StoryService.get_story(db, story_id, user_id)

        return ChapterRepository.get_all(
            db, story_id, user_id
        )

    @staticmethod
    def get_chapter(
        db: Session,
        chapter_id: UUID,
        user_id: UUID,
        lock: bool = False
    ):
        chapter = ChapterRepository.get_by_id(
            db, chapter_id, user_id, lock=lock
        )

        if chapter is None:
            raise HTTPException(
                status_code=404,
                detail="Chapter not found"
            )

        return chapter

    @staticmethod
    def update_chapter(
        db: Session,
        chapter_id: UUID,
        user_id: UUID,
        data: ChapterUpdate
    ):
        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            if value is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{key} cannot be null"
                )

        chapter = ChapterService.get_chapter(
            db, chapter_id, user_id, lock=True
        )

        try:
            return ChapterRepository.update(
                db, chapter, update_data
            )

        except IntegrityError as exc:
            db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise HTTPException(
                    status_code=409,
                    detail="Chapter number already exists in this story"
                )

            raise

    @staticmethod
    def delete_chapter(
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ):
        chapter = ChapterService.get_chapter(
            db, chapter_id, user_id, lock=True
        )

        ChapterRepository.delete(db, chapter)

    @staticmethod
    def get_revisions(
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ):
        ChapterService.get_chapter(
            db, chapter_id, user_id
        )

        return ChapterRepository.get_revisions(
            db, chapter_id, user_id
        )