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
    pass

if __name__ == "__main__":
    import parser
    args = parser.parse()
    D = GraphDatabase.driver(URI, auth=AUTH)
    # Delete DB?
    if args.k:
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            with driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
        print("Deleted the Database.")

    import db_populate
    db_populate.main(driver=GraphDatabase.driver(URI, auth=AUTH), args=args)

    db_requests.print_graph_summary(driver=GraphDatabase.driver(URI, auth=AUTH))

    # Simple pronting of Nodes and Relationships
    # db_to_json = db_requests.dump_neo4j_to_json(driver=GraphDatabase.driver(URI, auth=AUTH))
    # printers.print_graph_dict(db_to_json[0])

    # table = db_requests.convert_db_json_to_table(db_to_json[0], primary_node="Student", sort_by_prop="class_code")
    # print(table)
    # print(table.to_json())
    # print(table.to_html())
    students = db_requests.neo4j_query(driver=GraphDatabase.driver(URI, auth=AUTH), node_labels=["Student"])
    classes = db_requests.neo4j_query(driver=GraphDatabase.driver(URI, auth=AUTH), node_labels=["Class"])
    enrolled = db_requests.neo4j_query(driver=GraphDatabase.driver(URI, auth=AUTH), node_labels=["Student"], rel_types=["ENROLLED_IN"])
    printers.print_graph_dict(enrolled)

    main()

