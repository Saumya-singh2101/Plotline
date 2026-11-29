from functools import lru_cache
from typing import TypeVar

from groq import Groq
from pydantic import BaseModel

from app.config import settings


T = TypeVar("T", bound=BaseModel)


@lru_cache
def get_groq_client() -> Groq:
    return Groq(
        api_key=settings.GROQ_API_KEY,
        timeout=60.0,
        max_retries=2
    )


class GroqService:

    @staticmethod
    def generate(
        prompt: str,
        system_prompt: str = "You are a helpful AI assistant.",
        temperature: float = 0.2,
        max_tokens: int = 2048
    ) -> str:

        client = get_groq_client()

        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_completion_tokens=max_tokens
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty response")

        return content

    @staticmethod
    def generate_structured(
        prompt: str,
        response_schema: type[T],
        system_prompt: str = "Extract structured information accurately.",
        temperature: float = 0.1,
        max_tokens: int = 8192
    ) -> T:

        client = get_groq_client()

        schema = response_schema.model_json_schema()

        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_completion_tokens=max_tokens,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": response_schema.__name__,
                    "strict": False,
                    "schema": schema
                }
            }
        )

        choice = response.choices[0]

        if choice.finish_reason == "length":
            raise RuntimeError("Structured response was truncated")

        content = choice.message.content

        if not content:
            raise RuntimeError("Groq returned an empty response")

        return response_schema.model_validate_json(content)