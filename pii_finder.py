import re

PATTERNS = {
    "phone": r"\b\d{3}[ -]?\d{3}[ -]?\d{4}\b", 
    "email": r"[\w.]+@[\w.]+\w", 
    "nic": r"\b\d{9}[VvXx]\b|\b\d{12}\b"
}

with open("test_set/doc_01.txt", "r", encoding="utf-8") as f:
    text = f.read()

for name, pattern in PATTERNS.items():
    for m in re.finditer(pattern, text):
        print(f"{name}: {m.group()} ({m.start()}-{m.end()})")






