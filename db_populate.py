from neo4j import GraphDatabase
import sys

def main(driver, args):
    if args.d == "friends":
        import populations.friends as friends
        module = friends
    elif args.d == "school":
        import populations.school as school
        module = school
    print(f"Starting db population with {module.__name__}")

    with driver:
        try:
            module.main(driver)
        except Exception as e:
            print(f"[ERROR] - {e}")
            sys.exit(1)
