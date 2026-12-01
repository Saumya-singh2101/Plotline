import re
import unicodedata

from rapidfuzz import fuzz

from app.schemas.graph_rag import (
    MatchedEntity,
    QueryUnderstandingResult
)

from app.schemas.query_understanding import (
    EntityCandidate
)


class QueryUnderstandingService:

    FUZZY_THRESHOLD = 88.0

    MAX_MATCHES = 20

    MIN_FUZZY_LENGTH = 5

    @staticmethod
    def normalize(text: str) -> str:

        text = unicodedata.normalize(
            "NFKC",
            text
        ).casefold()

        text = re.sub(
            r"[^\w\s]",
            " ",
            text
        )

        return " ".join(text.split())

    @staticmethod
    def contains_phrase(
        query: str,
        phrase: str
    ) -> bool:

        if not phrase:
            return False

        return (
            f" {phrase} "
            in f" {query} "
        )

    @classmethod
    def generate_windows(
        cls,
        query: str,
        token_count: int
    ) -> list[str]:

        tokens = query.split()

        if token_count <= 0:
            return []

        if token_count > len(tokens):
            return []

        return [
            " ".join(
                tokens[index:index + token_count]
            )
            for index in range(
                len(tokens) - token_count + 1
            )
        ]

    @classmethod
    def fuzzy_score(
        cls,
        query: str,
        candidate: str
    ) -> float:

        if len(candidate) < cls.MIN_FUZZY_LENGTH:
            return 0.0

        candidate_tokens = candidate.split()

        windows = cls.generate_windows(
            query,
            len(candidate_tokens)
        )

        if not windows:
            return 0.0

        return max(
            fuzz.ratio(window, candidate)
            for window in windows
        )

    @classmethod
    def match_candidate(
        cls,
        query: str,
        candidate: EntityCandidate
    ) -> MatchedEntity | None:

        names = {
            cls.normalize(candidate.name),
            cls.normalize(candidate.normalized_name)
        }

        names.discard("")

        aliases = {
            cls.normalize(alias)
            for alias in candidate.aliases
            if alias.strip()
        }

        aliases.discard("")

        score = 0.0

        method = None

        if any(
            cls.contains_phrase(query, name)
            for name in names
        ):

            score = 1.0
            method = "exact"

        elif any(
            cls.contains_phrase(query, alias)
            for alias in aliases
        ):

            score = 0.95
            method = "alias"

        else:

            searchable_names = names | aliases

            best_score = max(
                (
                    cls.fuzzy_score(query, name)
                    for name in searchable_names
                ),
                default=0.0
            )

            if best_score >= cls.FUZZY_THRESHOLD:

                score = best_score / 100
                method = "fuzzy"

        if method is None:
            return None

        return MatchedEntity(
            entity_id=candidate.entity_id,
            name=candidate.name,
            entity_type=candidate.entity_type,
            normalized_name=candidate.normalized_name,
            revision_id=candidate.revision_id,
            match_score=round(score, 4),
            match_method=method
        )

    @classmethod
    def understand(
        cls,
        query: str,
        candidates: list[EntityCandidate],
        max_matches: int = MAX_MATCHES
    ) -> QueryUnderstandingResult:

        if not isinstance(query, str):
            raise TypeError("Query must be text")

        if not 1 <= max_matches <= cls.MAX_MATCHES:
            raise ValueError("Invalid maximum matches")

        normalized_query = cls.normalize(query)

        if not normalized_query:
            raise ValueError("Query cannot be empty")

        matched = {}

        for candidate in candidates:

            result = cls.match_candidate(
                normalized_query,
                candidate
            )

            if result is None:
                continue

            existing = matched.get(result.entity_id)

            if (
                existing is None
                or result.match_score > existing.match_score
            ):
                matched[result.entity_id] = result

        method_priority = {
            "exact": 0,
            "alias": 1,
            "fuzzy": 2
        }

        ranked = sorted(
            matched.values(),
            key=lambda item: (
                method_priority[item.match_method],
                -item.match_score,
                -len(item.normalized_name),
                item.entity_id
            )
        )

        warnings = []

        if not ranked:

            warnings.append(
                "No named entities matched the query. "
                "Graph retrieval may require alternative seeds."
            )

        if any(
            item.match_method == "fuzzy"
            for item in ranked
        ):

            warnings.append(
                "Fuzzy entity matches are approximate "
                "and may require disambiguation."
            )

        if len(ranked) > max_matches:

            warnings.append(
                "Entity matches exceeded the configured limit."
            )

        return QueryUnderstandingResult(
            original_query=query,
            normalized_query=normalized_query,
            matched_entities=ranked[:max_matches],
            warnings=warnings
        )
