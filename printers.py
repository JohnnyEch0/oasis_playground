import json

def print_json_table(data: dict):
    # Extract column headers
    headers = [col["property"] for col in data["columns"]]

    # Extract rows (cell values in column order)
    rows = []
    for row in data["rows"]:
        rows.append([cell["value"] for cell in row["cells"]])

    # Calculate column widths
    col_widths = [
        max(len(str(h)), max(len(str(r[i])) for r in rows))
        for i, h in enumerate(headers)
    ]

    # Helpers
    def separator():
        return "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    def format_row(values):
        return "|" + "|".join(
            f" {str(v).ljust(w)} " for v, w in zip(values, col_widths)
        ) + "|"

    # Print table
    print(separator())
    print(format_row(headers))
    print(separator())
    for r in rows:
        print(format_row(r))
    print(separator())

def print_graph_dict(db_dict):
    print("#### Step 1: Extracting Raw Nodes+Relations from the DB ####")
    LIM = "_____"
    print(f"\n{LIM}{LIM}Graph as Dictionary{LIM}{LIM}")
    for k,v in db_dict.items() :
        print(LIM, k, LIM )
        for element in v:
            print(element)
    print(f"\n{LIM}{LIM}END: Graph as Dictionary{LIM}{LIM}\n")


if __name__ == "__main__":
    with open("data/ex2.json", "r") as f:
        data = json.load(f)
    print_json_table(data)

