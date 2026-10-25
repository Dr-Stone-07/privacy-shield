from pii_finder import find_pii

import json

def evaluate(name):
    # Create counters
    hits = 0
    misses = 0
    false_alarms = 0

    # Build both file paths
    text_path = f"test_set/{name}.txt"
    json_path = f"test_set/{name}.json"

    # Read the text file
    with open(text_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Read the JSON labels
    with open(json_path, "r", encoding="utf-8") as f:
        labels = json.load(f)

    # Find PII in the text
    results = find_pii(text)

    # Print the document header
    print(f"\n--- {name} ---")

    # Check each label
    for item in labels:
        if item["type"] == "name":
            continue

        if any(result["value"] == item["value"] and result["type"] == item["type"] for result in results):
            print(f"HIT: {item['type']} {item['value']}")
            hits += 1
        else:
            print(f"MISSING: {item['type']} {item['value']}")
            misses += 1

    # Check for false alarms
    label_values = [item["value"] for item in labels]
    for result in results:
        if result["value"] not in label_values:
            print(f"FALSE ALARM: {result['type']} {result['value']}")
            false_alarms += 1

    # Return counts for this document
    return {
        "hit": hits,
        "miss": misses,
        "false_alarm": false_alarms
    }

    # Print evaluation metrics
    print(f"--- Evaluation Metrics for {name} ---")
    print(f"Hits: {hits}")
    print(f"Misses: {misses}")
    print(f"False Alarms: {false_alarms}")

# Check both documents
documents = ["doc_01", "doc_02", "doc_03", "doc_04", "doc_05", "doc_06", "doc_07", "doc_08", "doc_09", "doc_10"]

# Create total dictionary
total = {
    "hit": 0,
    "miss": 0,
    "false_alarm": 0
}

for doc in documents:
    counts = evaluate(doc)

    for key in total:
        total[key] += counts[key]

# Print total
print("\nTOTAL:", total)



