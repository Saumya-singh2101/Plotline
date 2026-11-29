import logging

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from neo4j.exceptions import Neo4jError, DriverError

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse

from app.schemas.graph import StoryGraphResponse

from app.services.story_service import StoryService

from app.services.graph_query_service import (
    GraphQueryService
)


logger = logging.getLogger(__name__)


router = APIRouter(
    tags=["Knowledge Graph"]
)


@router.get(
    "/stories/{story_id}/graph",
    response_model=StoryGraphResponse
)
def get_story_graph(
    story_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(
        get_current_user
    )
):

    # Verify ownership using PostgreSQL.

    StoryService.get_story(
        db,
        story_id,
        current_user.user_id
    )

    # Release PostgreSQL transaction before
    # communicating with Neo4j.

    db.rollback()

    try:

        return GraphQueryService.get_story_graph(
            story_id=story_id,
            user_id=current_user.user_id
        )

    except (Neo4jError, DriverError):

        logger.exception(
            "Failed to retrieve knowledge graph"
        )

        raise HTTPException(
            status_code=503,
            detail="Knowledge graph service unavailable"
        )