import logging
from populations._students import TEST_STUDENTS

logger = logging.getLogger("Tests")

def fetch_nodes_test(driver):
    from db_requests import fetch_nodes

    # basic fetch nodes tests
    r = fetch_nodes(driver, label="Student")
    assert len(r) == 4
    assert r[0]["l_name"] in [s[1] for s in TEST_STUDENTS], f"Unexpected last name {r[0]['l_name']}"
    r = fetch_nodes(driver, label="Cookie")
    assert r == [], f"Expected None, got {r}"

    # Injection test
    try:
        r = fetch_nodes(driver, label="Student`; DELETE")
        raise AssertionError("Expected ValueError for invalid label, but none was raised.")
    except ValueError:
        r = None

    # limit test
    r = fetch_nodes(driver, label="Student", limit=2)
    assert len(r) == 2, f"Expected 2, got {len(r)}"

    # where test
    r = fetch_nodes(driver, label="Student", where_props={"f_name": "Alice"})
    assert len(r) == 1, f"Expected 1, got {len(r)}"
    assert r[0]["f_name"] in [s[0] for s in TEST_STUDENTS], f"Expected Alice, got {r[0]['f_name']}"
    r = fetch_nodes(driver=driver, label="Class", where_props={"class_code": "CS101"})
    assert len(r) == 1, f"Expected 1, got {len(r)}"
    assert r[0]["class_code"] == "CS101", f"Expected CS101, got {r[0]['class_code']}"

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

    fetch_nodes_test(driver)






