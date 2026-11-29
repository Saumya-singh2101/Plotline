import logging
import time

from app.services.groq_service import GroqService
from app.schemas.extraction import (
    CharacterExtractionResponse
)
from app.prompts.extraction import (
    CHARACTER_EXTRACTION_SYSTEM_PROMPT,
    build_character_extraction_prompt
)


logger = logging.getLogger(__name__)


class CharacterExtractionService:

    @staticmethod
    def extract_characters(
        chapter_content: str
    ) -> CharacterExtractionResponse:

        if not chapter_content.strip():
            return CharacterExtractionResponse(
                characters=[],
                warnings=["Chapter content is empty"]
            )

        start_time = time.perf_counter()

        prompt = build_character_extraction_prompt(
            chapter_content
        )

        result = GroqService.generate_structured(
            prompt=prompt,
            response_schema=CharacterExtractionResponse,
            system_prompt=CHARACTER_EXTRACTION_SYSTEM_PROMPT,
            temperature=0.1,
            max_tokens=8192
        )

        validated_result = (
            CharacterExtractionService.validate_evidence(
                result,
                chapter_content
            )
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            "Extracted %d characters in %.2f seconds",
            len(validated_result.characters),
            elapsed_time
        )

        return validated_result

    @staticmethod
    def validate_evidence(
        result: CharacterExtractionResponse,
        chapter_content: str
    ) -> CharacterExtractionResponse:

        valid_characters = []

        for character in result.characters:

            valid_evidence = []

            for evidence in character.evidence:

                if evidence.supporting_text in chapter_content:
                    valid_evidence.append(evidence)

                else:
                    result.warnings.append(
                        f"Invalid evidence for {character.name}"
                    )

            valid_facts = []

            for fact in character.facts:

                if (
                    fact.evidence.supporting_text
                    in chapter_content
                ):
                    valid_facts.append(fact)

                else:
                    result.warnings.append(
                        f"Unsupported evidence for "
                        f"{character.name}: {fact.attribute}"
                    )

            if not valid_evidence:

                result.warnings.append(
                    f"Rejected character {character.name}: "
                    "No valid supporting evidence"
                )

                continue

            character.evidence = valid_evidence
            character.facts = valid_facts

            valid_characters.append(character)

        result.characters = valid_characters

        return result