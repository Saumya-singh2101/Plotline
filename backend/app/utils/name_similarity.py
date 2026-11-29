from rapidfuzz import fuzz

from app.utils.name_normalizer import NameNormalizer


class NameSimilarity:

    @staticmethod
    def calculate_similarity(
        first_name: str,
        second_name: str,
        ignore_titles: bool = False
    ) -> float:

        if ignore_titles:
            first = NameNormalizer.remove_titles(first_name)
            second = NameNormalizer.remove_titles(second_name)

        else:
            first = NameNormalizer.normalize(first_name)
            second = NameNormalizer.normalize(second_name)

        if not first or not second:
            return 0.0

        if first == second:
            return 100.0

        ratio = fuzz.ratio(first, second)

        token_sort = fuzz.token_sort_ratio(
            first,
            second
        )

        weighted_ratio = fuzz.WRatio(
            first,
            second
        )

        final_score = (
            0.5 * ratio
            + 0.3 * token_sort
            + 0.2 * weighted_ratio
        )

        return round(final_score, 2)

    @classmethod
    def find_candidates(
        cls,
        query_name: str,
        candidate_names: list[str],
        threshold: float = 75.0,
        limit: int = 5,
        ignore_titles: bool = False
    ) -> list[dict]:

        if not 0 <= threshold <= 100:
            raise ValueError(
                "Threshold must be between 0 and 100"
            )

        if limit < 1:
            raise ValueError(
                "Limit must be at least 1"
            )

        matches = []

        for candidate in candidate_names:

            score = cls.calculate_similarity(
                query_name,
                candidate,
                ignore_titles=ignore_titles
            )

            if score >= threshold:

                matches.append({
                    "name": candidate,
                    "similarity_score": score
                })

        matches.sort(
            key=lambda match: match["similarity_score"],
            reverse=True
        )

        return matches[:limit]