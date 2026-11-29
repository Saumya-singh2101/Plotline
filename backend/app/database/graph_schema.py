import logging

from app.config import settings

from app.database.neo4j import (
    get_neo4j_driver,
    close_neo4j_driver
)


logger = logging.getLogger(__name__)


CONSTRAINTS = [

    """
    CREATE CONSTRAINT plotline_story_id IF NOT EXISTS
    FOR (s:Story)
    REQUIRE s.story_id IS UNIQUE
    """,

    """
    CREATE CONSTRAINT plotline_chapter_id IF NOT EXISTS
    FOR (c:Chapter)
    REQUIRE c.chapter_id IS UNIQUE
    """,

    """
    CREATE CONSTRAINT plotline_revision_id IF NOT EXISTS
    FOR (r:Revision)
    REQUIRE r.revision_id IS UNIQUE
    """,

    """
    CREATE CONSTRAINT plotline_entity_id IF NOT EXISTS
    FOR (e:Entity)
    REQUIRE e.entity_id IS UNIQUE
    """,

    """
    CREATE CONSTRAINT plotline_fact_id IF NOT EXISTS
    FOR (f:Fact)
    REQUIRE f.fact_id IS UNIQUE
    """,

    """
    CREATE CONSTRAINT plotline_claim_id IF NOT EXISTS
    FOR (r:RelationshipClaim)
    REQUIRE r.claim_id IS UNIQUE
    """
]


INDEXES = [

    """
    CREATE INDEX plotline_story_owner IF NOT EXISTS
    FOR (s:Story)
    ON (s.user_id)
    """,

    """
    CREATE INDEX plotline_entity_lookup IF NOT EXISTS
    FOR (e:Entity)
    ON (e.story_id, e.entity_type, e.normalized_name)
    """,

    """
    CREATE INDEX plotline_chapter_lookup IF NOT EXISTS
    FOR (c:Chapter)
    ON (c.story_id, c.chapter_number)
    """,

    """
    CREATE INDEX plotline_revision_lookup IF NOT EXISTS
    FOR (r:Revision)
    ON (r.chapter_id)
    """,

    """
    CREATE INDEX plotline_fact_lookup IF NOT EXISTS
    FOR (f:Fact)
    ON (f.entity_id, f.attribute)
    """,

    """
    CREATE INDEX plotline_claim_lookup IF NOT EXISTS
    FOR (r:RelationshipClaim)
    ON (r.story_id, r.relationship_type)
    """
]


def initialize_graph_schema() -> dict:

    driver = get_neo4j_driver()

    with driver.session(
        database=settings.NEO4J_DATABASE
    ) as session:

        for query in CONSTRAINTS:

            session.run(query).consume()

        for query in INDEXES:

            session.run(query).consume()

        constraint_result = session.run(
            """
            SHOW CONSTRAINTS
            YIELD name
            WHERE name STARTS WITH 'plotline_'
            RETURN name
            ORDER BY name
            """
        )

        constraints = [
            record["name"]
            for record in constraint_result
        ]

        index_result = session.run(
            """
            SHOW INDEXES
            YIELD name, state
            WHERE name STARTS WITH 'plotline_'
            RETURN name, state
            ORDER BY name
            """
        )

        indexes = [
            record.data()
            for record in index_result
        ]

    logger.info(
        "Graph schema initialized: "
        "%d constraints and %d indexes",
        len(constraints),
        len(indexes)
    )

    return {
        "status": "success",
        "constraint_count": len(constraints),
        "index_count": len(indexes),
        "constraints": constraints,
        "indexes": indexes
    }


if __name__ == "__main__":

    try:

        result = initialize_graph_schema()

        print("Graph schema initialized successfully")

        print(
            "Constraints:",
            result["constraint_count"]
        )

        print(
            "Indexes:",
            result["index_count"]
        )

        print("\nConstraint details:")

        for constraint in result["constraints"]:
            print(constraint)

        print("\nIndex details:")

        for index in result["indexes"]:
            print(
                index["name"],
                "-",
                index["state"]
            )

    finally:

        close_neo4j_driver()
        