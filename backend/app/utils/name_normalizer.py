import re
import unicodedata


class NameNormalizer:

    TITLES = {
        "king",
        "queen",
        "prince",
        "princess",
        "lord",
        "lady",
        "sir",
        "doctor",
        "dr",
        "captain",
        "general",
        "commander",
        "emperor",
        "empress",
        "duke",
        "duchess",
        "master",
        "professor"
    }

    @staticmethod
    def normalize(name: str) -> str:

        # Normalize Unicode characters
        name = unicodedata.normalize("NFKC", name)

        # Standardize capitalization
        name = name.casefold()

        # Remove punctuation
        name = re.sub(r"[^\w\s]", " ", name)

        # Collapse multiple spaces
        name = re.sub(r"\s+", " ", name)

        return name.strip()

    @classmethod
    def remove_titles(cls, name: str) -> str:

        normalized_name = cls.normalize(name)

        words = normalized_name.split()

        while words and words[0] in cls.TITLES:
            words.pop(0)

        return " ".join(words)

    @classmethod
    def get_name_variants(cls, name: str) -> list[str]:

        normalized = cls.normalize(name)

        without_titles = cls.remove_titles(name)

        variants = [
            normalized,
            without_titles
        ]

        return list(
            dict.fromkeys(
                variant
                for variant in variants
                if variant
            )
        )

    @classmethod
    def is_exact_match(
        cls,
        first_name: str,
        second_name: str
    ) -> bool:

        first = cls.normalize(first_name)
        second = cls.normalize(second_name)

        return bool(first and first == second)