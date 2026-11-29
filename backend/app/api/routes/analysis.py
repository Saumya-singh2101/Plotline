import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from groq import APIError, RateLimitError
from pydantic import ValidationError

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse
from app.schemas.analysis import ChapterAnalysisResponse
from app.services.analysis_service import AnalysisService


logger = logging.getLogger(__name__)

router = APIRouter(tags=["AI Intelligence"])


@router.post(
    "/chapters/{chapter_id}/analyze",
    response_model=ChapterAnalysisResponse
)
def analyze_chapter(
    chapter_id: UUID,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):

    try:
        return AnalysisService.analyze_chapter(
            db,
            chapter_id,
            user.user_id
        )

    except RateLimitError:
        logger.warning("Groq API rate limit exceeded")

        raise HTTPException(
            status_code=429,
            detail="AI rate limit exceeded. Please retry later."
        )

    except APIError as exc:
        logger.exception("Groq API request failed")

        raise HTTPException(
            status_code=502,
            detail="AI provider request failed"
        ) from exc

    except (ValidationError, RuntimeError) as exc:
        logger.exception("AI output validation failed")

        raise HTTPException(
            status_code=502,
            detail="AI returned an invalid extraction response"
        ) from exc