import json

def check_doc(name):
    # Build both file paths
    text_path = f"test_set/{name}.txt"
    json_path = f"test_set/{name}.json"

    # Read the text file
    with open(text_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Read the JSON labels
    with open(json_path, "r", encoding="utf-8") as f:
        labels = json.load(f)

    # Print the document header
    print(f"\n--- {name} ---")

    # Check each label
    for item in labels:
        if item["value"] in text:
            print(f"OK: {item['type']} {item['value']}")
        else:
            print(f"MISSING: {item['type']} {item['value']}")


# Check both documents
documents = ["doc_01", "doc_02"]

for name in documents:
    check_doc(name)
