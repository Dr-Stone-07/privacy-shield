import json

with open("test_set/doc_01.txt", "r", encoding="utf-8") as f:
    text = f.read()

with open("test_set/doc_01.json", "r", encoding="utf-8") as f:
    labels = json.load(f)

for item in labels:
    if item['value'] in text:
        print(f"OK: {item['type']} {item['value']}")

    else:
        print(f"MISSING: {item['type']} {item['value']}")