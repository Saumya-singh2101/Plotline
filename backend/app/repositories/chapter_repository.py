from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.story import Story
from app.models.chapter import Chapter
from app.models.revision import ChapterRevision


class ChapterRepository:

    @staticmethod
    def create(db: Session, chapter: Chapter):
        db.add(chapter)
        db.flush()

        revision = ChapterRevision(
            chapter_id=chapter.chapter_id,
            content=chapter.content
        )

        db.add(revision)
        db.commit()
        db.refresh(chapter)

        return chapter

    @staticmethod
    def get_all(
        db: Session,
        story_id: UUID,
        user_id: UUID
    ):
        statement = (
            select(Chapter)
            .join(Story, Chapter.story_id == Story.story_id)
            .where(
                Chapter.story_id == story_id,
                Story.user_id == user_id
            )
            .order_by(Chapter.chapter_number)
        )

        return db.scalars(statement).all()

    @staticmethod
    def get_by_id(
        db: Session,
        chapter_id: UUID,
        user_id: UUID,
        lock: bool = False
    ):
        statement = (
            select(Chapter)
            .join(Story, Chapter.story_id == Story.story_id)
            .where(
                Chapter.chapter_id == chapter_id,
                Story.user_id == user_id
            )
        )

        if lock:
            statement = statement.with_for_update(of=Chapter)

        return db.scalar(statement)

    @staticmethod
    def update(
        db: Session,
        chapter: Chapter,
        data: dict
    ):
        content_changed = (
            "content" in data
            and data["content"] != chapter.content
        )

        for key, value in data.items():
            setattr(chapter, key, value)

        if content_changed:
            revision = ChapterRevision(
                chapter_id=chapter.chapter_id,
                content=chapter.content
            )

            db.add(revision)

        db.commit()
        db.refresh(chapter)

        return chapter

    @staticmethod
    def delete(db: Session, chapter: Chapter):
        db.delete(chapter)
        db.commit()

    @staticmethod
    def get_revisions(
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ):
        statement = (
            select(ChapterRevision)
            .join(
                Chapter,
                ChapterRevision.chapter_id == Chapter.chapter_id
            )
            .join(
                Story,
                Chapter.story_id == Story.story_id
            )
            .where(
                ChapterRevision.chapter_id == chapter_id,
                Story.user_id == user_id
            )
            .order_by(ChapterRevision.created_at.desc())
        )

        return db.scalars(statement).all()