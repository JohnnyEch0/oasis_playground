from neo4j import Driver
import json


def print_graph_summary(driver: Driver) -> None:
    """
    Print useful summary information about the Neo4j graph.
    Intended for debugging / development use.
    """

    queries = {
        "node_counts_by_label": """
            MATCH (n)
            RETURN labels(n) AS labels, count(*) AS count
            ORDER BY count DESC
        """,

        "relationship_counts_by_type": """
            MATCH ()-[r]->()
            RETURN type(r) AS type, count(*) AS count
            ORDER BY count DESC
        """,

        "top_node_degrees": """
            MATCH (n)
            RETURN labels(n) AS labels, id(n) AS id, size((n)--()) AS degree
            ORDER BY degree DESC
            LIMIT 10
        """,

        "relationship_patterns": """
            MATCH (a)-[r]->(b)
            RETURN labels(a) AS from, type(r) AS rel, labels(b) AS to, count(*) AS count
            ORDER BY count DESC
        """,

        "orphan_nodes": """
            MATCH (n)
            WHERE NOT (n)--()
            RETURN labels(n) AS labels, count(*) AS count
        """
    }

    with driver.session() as session:
        print("\n========== GRAPH SUMMARY ==========\n")

        # ---- Node counts ----
        print("Nodes by label:")
        result = session.run(queries["node_counts_by_label"])
        for record in result:
            print(f"  {record['labels']}: {record['count']}")
        print()

        # ---- Relationship counts ----
        print("Relationships by type:")
        result = session.run(queries["relationship_counts_by_type"])
        for record in result:
            print(f"  {record['type']}: {record['count']}")
        print()

        # ---- Relationship patterns ----
        print("Relationship patterns (from)-[rel]->(to):")
        result = session.run(queries["relationship_patterns"])
        for record in result:
            print(
                f"  {record['from']} -[:{record['rel']}]-> {record['to']}: {record['count']}"
            )
        print()



        # ---- Orphans ----
        print("Orphan nodes (no relationships):")
        result = session.run(queries["orphan_nodes"])
        found = False
        for record in result:
            found = True
            print(f"  {record['labels']}: {record['count']}")
        if not found:
            print("  None")

        print("\n===================================\n")



def dump_neo4j_to_json(
    driver,
    output_file: str | None = None
    ):

    data = {
        "nodes": [],
        "relationships": []
    }

    with driver.session() as session:
        # Fetch all nodes
        nodes_result = session.run("""
            MATCH (n)
            RETURN id(n) AS id, labels(n) AS labels, properties(n) AS properties
        """)
        for record in nodes_result:
            data["nodes"].append({
                "id": record["id"],
                "labels": record["labels"],
                "properties": dict(record["properties"])
            })

        # Fetch all relationships
        rels_result = session.run("""
            MATCH (a)-[r]->(b)
            RETURN
                id(r) AS id,
                type(r) AS type,
                id(a) AS start_node,
                id(b) AS end_node,
                properties(r) AS properties
        """)
        for record in rels_result:
            data["relationships"].append({
                "id": record["id"],
                "type": record["type"],
                "start_node": record["start_node"],
                "end_node": record["end_node"],
                "properties": dict(record["properties"])
            })

    driver.close()

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    return data, json.dumps(data, indent=2, ensure_ascii=False)


import pandas as pd
from typing import Dict, List, Union, Optional
import logging
logger = logging.getLogger("Main")

"""
====== Table Construction ======
"""
def node_lookups(json_data: Dict, node_types: str | List[str] ) -> tuple[Dict, Dict]:
    """ Creates 2 Dictionaries from the node data, indexable by id or node lable respectively """
    nodes_by_id: Dict = {}
    nodes_by_label: Dict = {}

    for node in json_data.get("nodes", []):
        node_id = node['id']
        label = node['labels'][0] if node['labels'] else 'Unknown'

        # Filter by node_types
        if node_types != "all" and label not in node_types:
            continue

        nodes_by_id[node_id] = {
            'id': node_id,
            'label': label,
            **node['properties']
        }

        if label not in nodes_by_label:
            nodes_by_label[label] = []
        nodes_by_label[label].append(node_id)

    logger.info(f"node_lookups(): \n    {nodes_by_id=}\n    {nodes_by_label=} \n")
    return nodes_by_id, nodes_by_label

def relationship_lookups(json_data: Dict, relationships: str | List[str], nodes_by_id:Dict) -> tuple[Dict, Dict]:
    rels_by_start: Dict = {}
    rels_by_type: Dict = {}

    for rel in json_data.get("relationships", []):
        rel_type = rel['type']

        # Filter by relationships
        if relationships != "all" and rel_type not in relationships:
            continue

        # Only include if both nodes are in our filtered set
        if rel['start_node'] not in nodes_by_id or rel['end_node'] not in nodes_by_id:
            continue

        start_id = rel['start_node']

        if start_id not in rels_by_start:
            rels_by_start[start_id] = []

        rels_by_start[start_id].append({
            'type': rel_type,
            'end_node': rel['end_node'],
            'properties': rel.get('properties', {})
        })

        if rel_type not in rels_by_type:
            rels_by_type[rel_type] = []
        rels_by_type[rel_type].append(rel)

    logger.info(f"relationship_lookups(): \n    {rels_by_start=}\n    {rels_by_type=} \n")
    return rels_by_start, rels_by_type

def label_prefixes(primary_label: str, connected_label: str) -> tuple[str, str]:
    if primary_label == connected_label:
        # If same label, use "source_" and "target_" prefixes
        start_prefix = f"source_{primary_label}"
        end_prefix = f"target_{connected_label}"
    else:
        start_prefix = primary_label
        end_prefix = connected_label
    return start_prefix, end_prefix

def add_nodes_to_row(node_data:Dict, row:Dict ,prefix:str) -> Dict:
    for key, val in node_data.items():
        if key != 'id' and key != 'label':
            row[f"{prefix}_{key}"] = val
    return row




def convert_db_json_to_table(
    json_data: Dict,
    node_types: str | List[str] = "all",
    relationships: str | List[str] = "all",
    primary_node: Optional[str] = None,
    sort_by_prop: Optional[str] = None
) -> pd.DataFrame:
    """
    Convert a Neo4j JSON structure to a tabular format.

    Args:
        json_data: Dict with 'nodes' and 'relationships' keys
        node_types: "all" or list of node label types to include
        relationships: "all" or list of relationship types to include
        primary_node: Node label to use as primary (leftmost columns)
        sort_by_prop: Property to sort primary nodes by

    Returns:
        pandas DataFrame with flattened graph structure
    """

    # Parse nodes and create lookup dictionaries
    nodes_by_id, nodes_by_label = node_lookups(json_data, node_types)

    # Parse relationships
    rels_by_start, rels_by_type = relationship_lookups(json_data, relationships, nodes_by_id)

    # Build table rows
    rows = []

    logging.info(f"convert_db_json_to_table():")
    """BUG:
    When request: primary node = "Classes", we do get ONLY the classes, not the classes as first column
    """

    # Determine primary node type
    if primary_node and primary_node in nodes_by_label:
        primary_nodes = nodes_by_label[primary_node]
        logging.info(f"convert_db_json_to_table(): {primary_node=} requested and found")

        # Sort by sort_by_prop if specified
        if sort_by_prop:
            primary_nodes = sorted(
                primary_nodes,
                key=lambda nid: nodes_by_id[nid].get(sort_by_prop, '')
            )

        # Build rows with primary node first
        for primary_id in primary_nodes:
            primary_data = nodes_by_id[primary_id]

            # Get relationships from this primary node
            if primary_id in rels_by_start:
                for rel in rels_by_start[primary_id]:
                    connected_node = nodes_by_id[rel['end_node']]

                    row = {}

                    # Determine prefix for start and end nodes
                    start_prefix, end_prefix = label_prefixes(primary_data['label'], connected_node['label'])


                    # Add primary node properties with prefix
                    row = add_nodes_to_row(primary_data, row=row, prefix=start_prefix)

                    """
                    for key, val in primary_data.items():
                        if key != 'id' and key != 'label':
                            row[f"{start_prefix}_{key}"] = val
                    """

                    # Add relationship type
                    row['relationship'] = rel['type']

                    # Add relationship properties
                    for key, val in rel['properties'].items():
                        row[f"rel_{key}"] = val

                    # Add connected node properties with prefix
                    row = add_nodes_to_row(connected_node, row=row, prefix=end_prefix)
                    # for key, val in connected_node.items():
                    #     if key != 'id' and key != 'label':
                    #         row[f"{end_prefix}_{key}"] = val

                    rows.append(row)
            else:
                # Primary node with no relationships
                row = {}
                for key, val in primary_data.items():
                    if key != 'id' and key != 'label':
                        row[f"{primary_data['label']}_{key}"] = val
                rows.append(row)

    else:
        if primary_node:
            logging.warning(f"convert_db_json_to_table(): {primary_node=} was requested but was not found.")
        # No primary node specified - create rows for all relationships
        for rel_type, rel_list in rels_by_type.items():
            for rel in rel_list:
                start_node = nodes_by_id[rel['start_node']]
                end_node = nodes_by_id[rel['end_node']]

                row = {}

                # Determine prefix for start and end nodes
                # If same label, use "source_" and "target_" prefixes
                start_prefix, end_prefix = label_prefixes(start_node['label'], end_node['label'])


                # Add start node properties
                row = add_nodes_to_row(start_node, row=row, prefix=start_prefix)
                # for key, val in start_node.items():
                #     if key != 'id' and key != 'label':
                #         row[f"{start_prefix}_{key}"] = val

                # Add relationship
                row['relationship'] = rel_type

                # Add relationship properties
                for key, val in rel.get('properties', {}).items():
                    row[f"rel_{key}"] = val

                # Add end node properties
                row = add_nodes_to_row(end_node, row=row, prefix=end_prefix)

                # for key, val in end_node.items():
                #     if key != 'id' and key != 'label':
                #         row[f"{end_prefix}_{key}"] = val

                rows.append(row)

        # Add nodes without relationships
        for node_id, node_data in nodes_by_id.items():
            if node_id not in rels_by_start:
                # Check if this node is an end node in any relationship
                is_end_node = any(
                    rel['end_node'] == node_id
                    for rel_list in rels_by_type.values()
                    for rel in rel_list
                )

                if not is_end_node:
                    row = {}
                    for key, val in node_data.items():
                        if key != 'id' and key != 'label':
                            row[f"{node_data['label']}_{key}"] = val
                    rows.append(row)

    # Create DataFrame
    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)

    # Reorder columns to put primary node columns first if specified
    if primary_node:
        # Handle both regular and source_ prefixed columns
        primary_cols = [col for col in df.columns
                       if col.startswith(f"{primary_node}_") or col.startswith(f"source_{primary_node}_")]
        rel_col = ['relationship'] if 'relationship' in df.columns else []
        rel_prop_cols = [col for col in df.columns if col.startswith('rel_')]
        other_cols = [col for col in df.columns
                     if col not in primary_cols and col not in rel_col and col not in rel_prop_cols]
        df = df[primary_cols + rel_col + rel_prop_cols + other_cols]

    return df

