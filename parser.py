import sys
import argparse

USAGE_MESSAGE = """
Oasis Test Environment, please add arguments from the list:
- "-d <dataset>", this is necessary, valid sets: school,  friends
- "-t", optional flag to enable testing mode
"""


def parse():
    args = sys.argv
    if len(args) < 2:
        print(USAGE_MESSAGE)
        sys.exit(0)
    p = argparse.ArgumentParser(description="Argparser")
    p.add_argument("-d", type=str)
    p.add_argument("-k", action="store_true")
    p.add_argument("-t", action="store_true")
    args = p.parse_args()
    if not args.k:
        print("--- Keeping Database intact, add -k to delete on start ---")

    # print(args)
    return args
