import json

from pydantic import BaseModel, Field

from app.schemas.graph_rag import (
    HybridEvidence,
    GraphRAGCitation
)

from app.services.embedding_service import EmbeddingService


class ContextResult(BaseModel):

    context: str

    token_count: int

    included_evidence: list[HybridEvidence] = Field(
        default_factory=list
    )

    citations: list[GraphRAGCitation] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


class ContextBuilderService:

    @classmethod
    def build(
        cls,
        evidence: list[HybridEvidence],
        token_budget: int = 3000
    ) -> ContextResult:

        if not 256 <= token_budget <= 8000:
            raise ValueError("Invalid context token budget")

        records = []
        citations = []
        included = []
        warnings = []
        seen = set()

        ranked = sorted(
            evidence,
            key=lambda item: (
                item.rank,
                item.evidence_id
            )
        )

        for item in ranked:

            if item.evidence_id in seen:
                continue

            citation_id = f"S{len(records) + 1}"

            record = {
                "citation_id": citation_id,
                "chapter_number": item.chapter_number,
                "chapter_id": str(item.chapter_id),
                "revision_id": str(item.revision_id),
                "evidence_type": item.evidence_type,
                "content": item.text,
                "supporting_text": item.supporting_text,
                "source_type": item.source_type
            }

            candidate = json.dumps(
                records + [record],
                ensure_ascii=False,
                indent=2
            )

            candidate_tokens = (
                EmbeddingService.count_tokens(candidate)
            )

            if candidate_tokens > token_budget:
                continue

            records.append(record)

            seen.add(item.evidence_id)

            included.append(item)

            citations.append(
                GraphRAGCitation(
                    citation_id=citation_id,
                    evidence_id=item.evidence_id,
                    chapter_id=item.chapter_id,
                    revision_id=item.revision_id,
                    chapter_number=item.chapter_number,
                    supporting_text=item.supporting_text
                )
            )

        context = json.dumps(
            records,
            ensure_ascii=False,
            indent=2
        )

        token_count = (
            EmbeddingService.count_tokens(context)
        )

        if len(included) < len(evidence):

            warnings.append(
                "Some evidence was excluded due to "
                "token budget or duplicate identifiers."
            )

        if not included:

            warnings.append(
                "No usable narrative evidence available."
            )

        return ContextResult(
            context=context,
            token_count=token_count,
            included_evidence=included,
            citations=citations,
            warnings=warnings
        )
