import math
import statistics


class RetrievalEvaluationService:

    @staticmethod
    def precision_at_k(
        retrieved_ids: list[str],
        relevant_ids: set[str],
        k: int
    ) -> float:

        if k <= 0:
            raise ValueError("K must be positive")

        retrieved = set(retrieved_ids[:k])

        hits = len(
            retrieved.intersection(relevant_ids)
        )

        return hits / k

    @staticmethod
    def recall_at_k(
        retrieved_ids: list[str],
        relevant_ids: set[str],
        k: int
    ) -> float:

        if k <= 0:
            raise ValueError("K must be positive")

        if not relevant_ids:
            return 0.0

        retrieved = set(retrieved_ids[:k])

        hits = len(
            retrieved.intersection(relevant_ids)
        )

        return hits / len(relevant_ids)

    @staticmethod
    def reciprocal_rank(
        retrieved_ids: list[str],
        relevant_ids: set[str]
    ) -> float:

        for rank, item in enumerate(
            retrieved_ids,
            start=1
        ):

            if item in relevant_ids:
                return 1.0 / rank

        return 0.0

    @staticmethod
    def hit_at_k(
        retrieved_ids: list[str],
        relevant_ids: set[str],
        k: int
    ) -> float:

        if k <= 0:
            raise ValueError("K must be positive")

        return float(
            any(
                item in relevant_ids
                for item in retrieved_ids[:k]
            )
        )

    @classmethod
    def evaluate_query(
        cls,
        retrieved_ids: list[str],
        relevant_ids: set[str],
        k: int
    ) -> dict:

        return {
            "precision_at_k": cls.precision_at_k(
                retrieved_ids,
                relevant_ids,
                k
            ),

            "recall_at_k": cls.recall_at_k(
                retrieved_ids,
                relevant_ids,
                k
            ),

            "reciprocal_rank": cls.reciprocal_rank(
                retrieved_ids[:k],
                relevant_ids
            ),

            "hit_at_k": cls.hit_at_k(
                retrieved_ids,
                relevant_ids,
                k
            )
        }

    @staticmethod
    def aggregate(
        evaluations: list[dict],
        latencies: list[float]
    ) -> dict:

        if not evaluations:
            raise ValueError("No evaluations supplied")

        if len(evaluations) != len(latencies):
            raise ValueError("Evaluation count mismatch")

        if any(
            not math.isfinite(x) or x < 0
            for x in latencies
        ):
            raise ValueError("Invalid latency")

        ordered = sorted(latencies)

        p95_index = max(
            0,
            math.ceil(0.95 * len(ordered)) - 1
        )

        return {
            "query_count": len(evaluations),

            "mean_precision_at_k": round(
                statistics.mean(
                    x["precision_at_k"]
                    for x in evaluations
                ),
                4
            ),

            "mean_recall_at_k": round(
                statistics.mean(
                    x["recall_at_k"]
                    for x in evaluations
                ),
                4
            ),

            "mean_reciprocal_rank": round(
                statistics.mean(
                    x["reciprocal_rank"]
                    for x in evaluations
                ),
                4
            ),

            "hit_rate_at_k": round(
                statistics.mean(
                    x["hit_at_k"]
                    for x in evaluations
                ),
                4
            ),

            "mean_latency_ms": round(
                statistics.mean(latencies) * 1000,
                3
            ),

            "median_latency_ms": round(
                statistics.median(latencies) * 1000,
                3
            ),

            "p95_latency_ms": round(
                ordered[p95_index] * 1000,
                3
            )
        }
