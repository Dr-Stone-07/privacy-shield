import json

with open("test_set/doc_01.json", "r", encoding="utf-8") as f:
    labels = json.load(f)   # json.load(f) is the line that turns the JSON text into a real Python list.

for item in labels:
    print(f"{item['type']}: {item['value']}")