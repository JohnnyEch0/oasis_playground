from neo4j import GraphDatabase
import sys
import tests

def main(driver, args, testing=False):
    if args.d == "friends":
        import populations.friends as friends
        module = friends
        t = None
    elif args.d == "school":
        import populations.school as school
        module = school
        t = [tests.test_neo4j_query_school]
    print(f"Starting db population with {module.__name__}")

    with driver:
        try:
            module.main(driver, testing)
        except Exception as e:
            print(f"[ERROR] db_populates Main()- {e}")
            sys.exit(1)
    print("DB Population Complete.")
    return t
