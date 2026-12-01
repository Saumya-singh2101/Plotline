import json

from uuid import UUID, uuid5, NAMESPACE_URL
from threading import RLock

from app.database.chroma import (
    get_narrative_collection,
    EMBEDDING_DIMENSION
)

_write_lock = RLock()


class VectorRepository:

    @staticmethod
    def generate_vector_id(
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID,
        revision_id: UUID,
        chunk_index: int
    ) -> str:

        identity = json.dumps(
            [
                str(user_id),
                str(story_id),
                str(chapter_id),
                str(revision_id),
                chunk_index
            ],
            separators=(",", ":")
        )

        return str(
            uuid5(
                NAMESPACE_URL,
                "plotline:narrative:v1:" + identity
            )
        )

    @staticmethod
    def revision_filter(
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID,
        revision_id: UUID
    ) -> dict:

        return {
            "$and": [
                {"user_id": str(user_id)},
                {"story_id": str(story_id)},
                {"chapter_id": str(chapter_id)},
                {"revision_id": str(revision_id)}
            ]
        }

    @classmethod
    def replace_revision_vectors(
        cls,
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID,
        revision_id: UUID,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict]
    ) -> int:

        count = len(ids)

        if count == 0:
            raise ValueError("No vectors supplied")

        if not (
            count == len(documents)
            == len(embeddings)
            == len(metadatas)
        ):
            raise ValueError("Vector batch length mismatch")

        if len(set(ids)) != count:
            raise ValueError("Duplicate vector IDs")

        if any(
            len(vector) != EMBEDDING_DIMENSION
            for vector in embeddings
        ):
            raise ValueError("Invalid embedding dimensions")

        scope = cls.revision_filter(
            user_id,
            story_id,
            chapter_id,
            revision_id
        )

        expected_metadata = {
            "user_id": str(user_id),
            "story_id": str(story_id),
            "chapter_id": str(chapter_id),
            "revision_id": str(revision_id)
        }

        for index, metadata in enumerate(metadatas):

            for key, value in expected_metadata.items():

                if metadata.get(key) != value:
                    raise ValueError("Vector scope mismatch")

            expected_id = cls.generate_vector_id(
                user_id,
                story_id,
                chapter_id,
                revision_id,
                metadata["chunk_index"]
            )

            if ids[index] != expected_id:
                raise ValueError("Vector identity mismatch")

        collection = get_narrative_collection()

        with _write_lock:

            existing = collection.get(
                where=scope,
                include=["metadatas"]
            )

            existing_ids = set(existing["ids"])

            collection.upsert(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )

            stale_ids = existing_ids - set(ids)

            if stale_ids:

                collection.delete(
                    ids=list(stale_ids),
                    where=scope
                )

            stored = collection.get(
                where=scope,
                include=["metadatas"]
            )

            if set(stored["ids"]) != set(ids):
                raise RuntimeError(
                    "Vector indexing verification failed"
                )

            return len(stored["ids"])

    @classmethod
    def get_revision_vectors(
        cls,
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID,
        revision_id: UUID
    ) -> dict:

        collection = get_narrative_collection()

        return collection.get(
            where=cls.revision_filter(
                user_id,
                story_id,
                chapter_id,
                revision_id
            ),
            include=["documents", "metadatas"]
        )
