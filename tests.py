import logging
from populations._students import TEST_STUDENTS

logger = logging.getLogger("Tests")

def fetch_nodes_test(driver):
    from db_requests import fetch_nodes

    # basic fetch nodes tests
    r = fetch_nodes(driver, label="Student")
    assert len(r) == len(TEST_STUDENTS), f"Expected {len(TEST_STUDENTS)}, got {len(r)}"
    assert r[0]["l_name"] in [s[1] for s in TEST_STUDENTS], f"Unexpected last name {r[0]['l_name']}"
    r = fetch_nodes(driver, label="Cookie")
    assert r == [], f"Expected None, got {r}"

    # Injection test
    # via label
    injection_labels = [
        "Student`; DELETE",
        "Student`) DETACH DELETE (n) //",
        "Student' OR '1'='1",
        "Student; DROP DATABASE",
        "Student$(echo hacked)",
        "Student|rm -rf",
        "Student<script>alert(1)</script>",
        "Student--comment",
        "Student/*comment*/",
        "Student\\nDELETE"
    ]
    for inj_label in injection_labels:
        try:
            fetch_nodes(driver, label=inj_label)
            raise AssertionError("Expected ValueError for injection-tests, but none was raised.")
        except ValueError:
            pass
    # via where_props
    inj_prompt = {"f_name' DELETE (n) //": "Alice"}
    safe_inj_promt = {"f_name": "Alice'; DELETE (n) //"}

    try:
        fetch_nodes(driver, label="Student", where_props=inj_prompt)
        raise AssertionError(f"Expected ValueError for injection-tests, but none was raised. {inj_prompt=}")
    except ValueError:
        pass
    assert fetch_nodes(driver, label="Student", where_props=safe_inj_promt) == [], f"Expected safe injection to return empty list, got {fetch_nodes(driver, label='Student', where_props=safe_inj_promt)}"

    # Students still present?
    assert len(fetch_nodes(driver, label="Student")) == len(TEST_STUDENTS), "Students missing after injection tests."


    # limit test
    r = fetch_nodes(driver, label="Student", limit=2)
    assert len(r) == 2, f"Expected 2, got {len(r)}"

    # where test
    r = fetch_nodes(driver, label="Student", where_props={"f_name": "Alice"})
    assert len(r) == 1, f"Expected 1, got {len(r)}"
    assert r[0]["f_name"] in [s[0] for s in TEST_STUDENTS], f"Expected Alice, got {r[0]['f_name']}"

    r = fetch_nodes(driver, label="Student", where_props={"l_name": "Johnson", "f_name": "Bob"})
    assert len(r) == 1, f"Expected 1, got {len(r)}"
    assert r[0]["l_name"] == "Johnson" and r[0]["f_name"] == "Bob", f"Expected Bob Johnson, got {r[0]['f_name']} {r[0]['l_name']}"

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






