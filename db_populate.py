from neo4j import GraphDatabase
import sys
import tests.fetch_nodes_test as fetch_nodes_test

def main(driver, args, testing=False):
    if args.d == "friends":
        import populations.friends as friends
        module = friends
    elif args.d == "school":
        import populations.school as school
        module = school
    print(f"Starting db population with {module.__name__}")

    with driver:
        try:
            module.main(driver, testing)
        except Exception as e:
            print(f"[ERROR] db_populates Main()- {e}")
            sys.exit(1)
    print("DB Population Complete.")
