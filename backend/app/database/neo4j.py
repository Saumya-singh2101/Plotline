import logging

from functools import lru_cache

from neo4j import GraphDatabase, Driver

from app.config import settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_neo4j_driver() -> Driver:

    driver = GraphDatabase.driver(
        settings.NEO4J_URI,
        auth=(
            settings.NEO4J_USERNAME,
            settings.NEO4J_PASSWORD
        ),
        max_connection_pool_size=10,
        connection_timeout=30.0
    )

    return driver


def verify_neo4j_connection() -> bool:

    driver = get_neo4j_driver()

    driver.verify_connectivity()

    logger.info("Neo4j connection established successfully")

    return True


def close_neo4j_driver() -> None:

    if get_neo4j_driver.cache_info().currsize:

        driver = get_neo4j_driver()

        driver.close()

        get_neo4j_driver.cache_clear()

        logger.info("Neo4j connection closed")


def test_neo4j_query() -> dict:

    driver = get_neo4j_driver()

    with driver.session(
        database=settings.NEO4J_DATABASE
    ) as session:

        result = session.run(
            """
            RETURN
                1 AS connection_test,
                'Plotline Knowledge Graph' AS message
            """
        )

        record = result.single()

        if record is None:
            raise RuntimeError(
                "Neo4j returned no result"
            )

        return record.data()