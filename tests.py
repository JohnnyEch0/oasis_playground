import logging
logger = logging.getLogger("Tests")

def test_neo4j_query_school(driver):
    """
    Necessary Functionality:
    - Request one node type
        - with filters
    - Request n node types
        - with filters
    - Request node types + relationships ( and the related node-types)
    """
    from db_requests import neo4j_query
    logger.info("__________Starting test_neo4j_query_school__________")
    from populations._students import ALICE, BOB, CHARLIE, DIANA
    from populations._classes import CS, MATH, PHYS

    # Test 1: Request Students only
    students = neo4j_query(driver, node_labels=["Student"])
    from printers import print_graph_dict
    names = { (s["properties"]["f_name"], s["properties"]["l_name"]) for s in students["nodes"]}
    assert names == {(ALICE[0], ALICE[1]), (BOB[0], BOB[1]), (CHARLIE[0], CHARLIE[1]), (DIANA[0], DIANA[1])}
    logger.info("Test 1 passed.")


    # Test 2: Request Classes only
    classes = neo4j_query(driver, node_labels=["Class"])
    print(classes)
    class_titles = { c["properties"]["class_code"] for c in classes["nodes"] if c["labels"] == ["Class"] }
    print(class_titles)
    assert class_titles == {CS.class_code, MATH.class_code, PHYS.class_code}
    logger.info("Test 2 passed.")

    # Test 3: Students+Filter
    filtered_students = neo4j_query(driver, node_labels=["Student"], filters={"f_name": "Alice"})
    assert len(filtered_students["nodes"]) == 1
    assert filtered_students["nodes"][0]["properties"]["l_name"] == "Smith"




