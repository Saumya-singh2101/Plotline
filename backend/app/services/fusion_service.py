import hashlib

from app.schemas.graph_rag import HybridEvidence

from app.services.hybrid_retrieval_service import (
    HybridRetrievalResult
)


class FusionService:

    RRF_K = 60

    @classmethod
    def reciprocal_rank_score(
        cls,
        rank: int
    ) -> float:

        if rank < 1:
            raise ValueError("Rank must be positive")

        return 1.0 / (cls.RRF_K + rank)

    @staticmethod
    def evidence_key(
        revision_id,
        supporting_text
    ) -> str:

        normalized = " ".join(
            supporting_text.casefold().split()
        )

        identity = f"{revision_id}:{normalized}"

        return hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()

    @classmethod
    def fuse(
        cls,
        retrieval: HybridRetrievalResult,
        top_k: int = 15
    ) -> list[HybridEvidence]:

        if not 1 <= top_k <= 100:
            raise ValueError("Invalid fusion limit")

        evidence = {}

        for item in retrieval.vector_results:

            key = cls.evidence_key(
                item.revision_id,
                item.text
            )

            existing = evidence.get(key)

            if existing is not None:
                if existing.vector_rank <= item.rank:
                    continue

            evidence[key] = HybridEvidence(
                evidence_id=key,
                evidence_type="vector_chunk",
                story_id=item.story_id,
                chapter_id=item.chapter_id,
                revision_id=item.revision_id,
                chapter_number=item.chapter_number,
                text=item.text,
                supporting_text=item.text,
                vector_rank=item.rank,
                vector_similarity=item.similarity,
                start_offset=item.start_offset,
                end_offset=item.end_offset,
                rank=1
            )

        for item in retrieval.graph_results:

            key = cls.evidence_key(
                item.revision_id,
                item.supporting_text
            )

            claim_text = (
                f"{item.source_entity} "
                f"{item.predicate} "
                f"{item.target_value}"
            )

            existing = evidence.get(key)

            if existing is not None:

                if (
                    existing.graph_rank is None
                    or item.rank < existing.graph_rank
                ):

                    existing.graph_rank = item.rank
                    existing.graph_confidence = item.confidence
                    existing.source_type = item.source_type

                if claim_text not in existing.text.splitlines():

                    existing.text += "\n" + claim_text

                continue

            evidence[key] = HybridEvidence(
                evidence_id=key,
                evidence_type=item.evidence_type,
                story_id=item.story_id,
                chapter_id=item.chapter_id,
                revision_id=item.revision_id,
                chapter_number=item.chapter_number,
                text=claim_text,
                supporting_text=item.supporting_text,
                graph_rank=item.rank,
                graph_confidence=item.confidence,
                source_type=item.source_type,
                rank=1
            )

        for item in evidence.values():

            score = 0.0

            if item.vector_rank is not None:

                score += cls.reciprocal_rank_score(
                    item.vector_rank
                )

            if item.graph_rank is not None:

                score += cls.reciprocal_rank_score(
                    item.graph_rank
                )

            item.fusion_score = score

        ranked = sorted(
            evidence.values(),
            key=lambda item: (
                -item.fusion_score,
                item.evidence_id
            )
        )[:top_k]

        for rank, item in enumerate(ranked, start=1):

            item.rank = rank

        return ranked
