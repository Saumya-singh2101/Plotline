from pydantic import BaseModel, Field


class GraphNode(BaseModel):

    id: str
    label: str
    entity_type: str
    normalized_name: str

    aliases: list[str] = Field(default_factory=list)

    description: str | None = None

    revision_id: str
    chapter_id: str
    chapter_number: int


class GraphEdge(BaseModel):

    id: str
    source: str
    target: str

    relationship_type: str

    description: str | None = None

    temporal_status: str

    supporting_text: str
    source_type: str
    confidence: float

    revision_id: str


class StoryGraphResponse(BaseModel):

    story_id: str

    node_count: int
    edge_count: int

    nodes: list[GraphNode] = Field(
        default_factory=list
    )

    edges: list[GraphEdge] = Field(
        default_factory=list
    )