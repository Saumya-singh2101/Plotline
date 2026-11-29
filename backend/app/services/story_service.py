from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.story import Story
from app.repositories.story_repository import StoryRepository
from app.schemas.story import StoryCreate, StoryUpdate


class StoryService:

    @staticmethod
    def create_story(
        db: Session,
        user_id: UUID,
        data: StoryCreate
    ):
        story = Story(
            user_id=user_id,
            **data.model_dump()
        )

        return StoryRepository.create(db, story)

    @staticmethod
    def get_stories(db: Session, user_id: UUID):
        return StoryRepository.get_all(db, user_id)

    @staticmethod
    def get_story(
        db: Session,
        story_id: UUID,
        user_id: UUID
    ):
        story = StoryRepository.get_by_id(
            db,
            story_id,
            user_id
        )

        if story is None:
            raise HTTPException(
                status_code=404,
                detail="Story not found"
            )

        return story

    @staticmethod
    def update_story(
        db: Session,
        story_id: UUID,
        user_id: UUID,
        data: StoryUpdate
    ):
        story = StoryService.get_story(
            db,
            story_id,
            user_id
        )

        update_data = data.model_dump(exclude_unset=True)

        if "title" in update_data and update_data["title"] is None:
            raise HTTPException(
                status_code=422,
                detail="Title cannot be null"
            )

        return StoryRepository.update(
            db,
            story,
            update_data
        )

    @staticmethod
    def delete_story(
        db: Session,
        story_id: UUID,
        user_id: UUID
    ):
        story = StoryService.get_story(
            db,
            story_id,
            user_id
        )

        StoryRepository.delete(db, story)