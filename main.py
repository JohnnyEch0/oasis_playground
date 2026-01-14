from neo4j import GraphDatabase, RoutingControl
import sys
import logging

import db_requests
import printers
import tests

logger = logging.getLogger("Main")
logging.basicConfig(level=logging.INFO)

URI = "neo4j://localhost:7687"
AUTH = ("neo4j" , "testTEST12345678")

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    try:
        driver.verify_connectivity()
    except Exception as e:
        print(e)
        sys.exit(1)

def main(tests):
    if not tests:
        return 0
    for test in tests:
        logger.info(f"Running test: {test.__name__}")

        test(GraphDatabase.driver(URI, auth=AUTH))
        logger.info(f"Test {test.__name__} passed.")

    pass

if __name__ == "__main__":
    import parser
    args = parser.parse()

    # Delete DB
    if args.k:
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            with driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
        print("Deleted the Database.")

    import db_populate
    t = db_populate.main(driver=GraphDatabase.driver(URI, auth=AUTH), args=args, testing=args.t)
    db_requests.print_graph_summary(driver=GraphDatabase.driver(URI, auth=AUTH))

    main(t)

