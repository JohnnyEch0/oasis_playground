from neo4j import GraphDatabase, RoutingControl
import sys
import logging

import db_requests
import printers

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

def main():
    return 0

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
    db_populate.main(driver=GraphDatabase.driver(URI, auth=AUTH), args=args, testing=args.t)
    db_requests.print_graph_summary(driver=GraphDatabase.driver(URI, auth=AUTH))
    # json = db_requests.dump_neo4j_to_json(driver=GraphDatabase.driver(URI, auth=AUTH))
    # print(db_requests.convert_db_json_to_table(json[0]))

    # printers.print_json_table(db_requests.convert_db_json_to_table(json[0]))
    print(db_requests.fetch_nodes(driver=GraphDatabase.driver(URI, auth=AUTH), label="Student", limit=5))

    main()
    print("All done!")


