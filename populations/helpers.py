from typing import Dict, Optional
from neo4j import Driver

def add_node(
    driver: Driver,
    label: str,
    key_props: Dict[str, object],
    other_props: Optional[Dict[str, object]] = None,
) -> None:
    """
    Create or update a node identified by (label + key_props).

    :param driver: Neo4j driver
    :param label: Node label, e.g. "Student"
    :param key_props: Natural key, e.g. {"student_id": 123}
    :param other_props: Additional properties
    """

    if not key_props:
        raise ValueError("key_props must not be empty")

    other_props = other_props or {}

    cypher = f"""
    MERGE (n:{label} {{ {', '.join(f'{k}: ${k}' for k in key_props)} }})
    SET n += $other_props
    """

    params = {**key_props, "other_props": other_props}


    with driver.session() as session:
        session.run(cypher, params)

def connect_nodes(
    driver: Driver,
    from_label: str,
    from_key: Dict[str, object],
    rel_type: str,
    to_label: str,
    to_key: Dict[str, object],
    rel_props: Optional[Dict[str, object]] = None,
    bidirectional: bool = False,
) -> None:
    """
    Create a relationship between two existing nodes.

    :param driver: Neo4j driver
    :param from_label: Start node label
    :param from_key: Start node key
    :param rel_type: Relationship type, e.g. "ENROLLED_IN"
    :param to_label: End node label
    :param to_key: End node key
    :param rel_props: Relationship properties
    :param bidirectional: If True, create reverse relationship too
    """

    if not from_key or not to_key:
        raise ValueError("Both from_key and to_key must be provided")

    rel_props = rel_props or {}

    match_from = ", ".join(f"{k}: $from_{k}" for k in from_key)
    match_to = ", ".join(f"{k}: $to_{k}" for k in to_key)

    cypher = f"""
    MATCH (a:{from_label} {{ {match_from} }})
    MATCH (b:{to_label} {{ {match_to} }})
    MERGE (a)-[r:{rel_type}]->(b)
    SET r += $rel_props
    """

    params = {
        **{f"from_{k}": v for k, v in from_key.items()},
        **{f"to_{k}": v for k, v in to_key.items()},
        "rel_props": rel_props,
    }

    with driver.session() as session:
        session.run(cypher, params)

        if bidirectional:
            reverse_cypher = f"""
            MATCH (a:{from_label} {{ {match_from} }})
            MATCH (b:{to_label} {{ {match_to} }})
            MERGE (b)-[r:{rel_type}]->(a)
            SET r += $rel_props
            """
            session.run(reverse_cypher, params)
