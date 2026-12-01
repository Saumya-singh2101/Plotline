import math

from uuid import UUID

from app.database.chroma import (
    get_narrative_collection,
    EMBEDDING_DIMENSION
)


class VectorSearchRepository:

    @staticmethod
    def build_search_filter(
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID | None = None,
        revision_id: UUID | None = None,
        allowed_revision_ids: list[UUID] | None = None
    ) -> dict:

        conditions = [
            {"user_id": str(user_id)},
            {"story_id": str(story_id)}
        ]

        if chapter_id is not None:
            conditions.append({
                "chapter_id": str(chapter_id)
            })

        if revision_id is not None:
            conditions.append({
                "revision_id": str(revision_id)
            })

        if allowed_revision_ids is not None:

            if not allowed_revision_ids:
                raise ValueError(
                    "Allowed revisions cannot be empty"
                )

            conditions.append({
                "revision_id": {
                    "$in": [
                        str(value)
                        for value in allowed_revision_ids
                    ]
                }
            })

        return {"$and": conditions}

    @staticmethod
    def empty_results() -> dict:

        return {
            "ids": [[]],
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    @classmethod
    def search(
        cls,
        query_embedding: list[float],
        user_id: UUID,
        story_id: UUID,
        top_k: int = 5,
        chapter_id: UUID | None = None,
        revision_id: UUID | None = None,
        allowed_revision_ids: list[UUID] | None = None
    ) -> dict:

        if len(query_embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                "Invalid query embedding dimensions"
            )

        if not all(
            math.isfinite(value)
            for value in query_embedding
        ):
            raise ValueError(
                "Invalid query embedding values"
            )

        if not 1 <= top_k <= 50:
            raise ValueError("Invalid top_k")

        if allowed_revision_ids == []:
            return cls.empty_results()

        collection = get_narrative_collection()

        scope = cls.build_search_filter(
            user_id=user_id,
            story_id=story_id,
            chapter_id=chapter_id,
            revision_id=revision_id,
            allowed_revision_ids=allowed_revision_ids
        )

        count = collection.count()

        if count == 0:
            return cls.empty_results()

        return collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, count),
            where=scope,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )
