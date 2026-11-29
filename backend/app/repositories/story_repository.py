from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.story import Story


class StoryRepository:

    @staticmethod
    def create(db: Session, story: Story):
        db.add(story)
        db.commit()
        db.refresh(story)
        return story

    @staticmethod
    def get_all(db: Session, user_id: UUID):
        statement = (
            select(Story)
            .where(Story.user_id == user_id)
            .order_by(Story.updated_at.desc())
        )

        return db.scalars(statement).all()

    @staticmethod
    def get_by_id(
        db: Session,
        story_id: UUID,
        user_id: UUID
    ):
        statement = select(Story).where(
            Story.story_id == story_id,
            Story.user_id == user_id
        )

        return db.scalar(statement)

    @staticmethod
    def update(
        db: Session,
        story: Story,
        data: dict
    ):
        for key, value in data.items():
            setattr(story, key, value)

        db.commit()
        db.refresh(story)

        return story

    @staticmethod
    def delete(db: Session, story: Story):
        db.delete(story)
        db.commit()