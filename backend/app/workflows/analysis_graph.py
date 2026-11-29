from langgraph.graph import StateGraph, START, END

from app.workflows.state import AnalysisState

from app.workflows.nodes import (
    character_extraction_node,
    relationship_extraction_node,
    entity_resolution_node,
    aggregation_node
)


def build_analysis_graph():

    workflow = StateGraph(AnalysisState)

    # Register all four nodes

    workflow.add_node(
        "extract_characters",
        character_extraction_node
    )

    workflow.add_node(
        "extract_relationships",
        relationship_extraction_node
    )

    workflow.add_node(
        "resolve_entities",
        entity_resolution_node
    )

    workflow.add_node(
        "aggregate_results",
        aggregation_node
    )

    # Parallel extraction

    workflow.add_edge(
        START,
        "extract_characters"
    )

    workflow.add_edge(
        START,
        "extract_relationships"
    )

    # Resolve entities after relationship extraction

    workflow.add_edge(
        "extract_relationships",
        "resolve_entities"
    )

    # Wait for both branches to complete

    workflow.add_edge(
        [
            "extract_characters",
            "resolve_entities"
        ],
        "aggregate_results"
    )

    # Complete the workflow

    workflow.add_edge(
        "aggregate_results",
        END
    )

    return workflow.compile()


analysis_graph = build_analysis_graph()