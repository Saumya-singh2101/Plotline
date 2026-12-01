from fastapi import FastAPI

from app.config import settings

import app.models

from app.api.routes.health import router as health_router
from app.api.routes.graph import router as graph_router
from app.api.routes.auth import router as auth_router
from app.api.routes.stories import router as story_router
from app.api.routes.chapters import router as chapter_router
from app.api.routes.analysis import router as analysis_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Story and World Intelligence",
    debug=settings.DEBUG
)


app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(story_router, prefix="/api/v1")
app.include_router(chapter_router, prefix="/api/v1")
app.include_router(analysis_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Welcome to Plotline",
        "tagline": "Imagine it. Write it. Visualize it. Explore it.",
        "docs": "/docs"
    }
app.include_router(
    graph_router,
    prefix="/api/v1"
)

from app.api.routes.retrieval import router as retrieval_router

app.include_router(
    retrieval_router,
    prefix="/api/v1"
)

from app.api.routes.graph_rag import router as graph_rag_router

app.include_router(
    graph_rag_router,
    prefix="/api/v1"
)
