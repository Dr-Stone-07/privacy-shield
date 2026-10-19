import re
from luhn import luhn_check

PATTERNS = {
    "phone": r"\b\d{3}[ -]?\d{3}[ -]?\d{4}\b", 
    "email": r"[\w.]+@[\w.]+\w", 
    "nic": r"\b\d{9}[VvXx]\b|\b\d{12}\b",
    "card": r"\b\d(?:[ -]?\d){12,18}\b"
}

with open("test_set/doc_01.txt", "r", encoding="utf-8") as f:
    text = f.read()

for name, pattern in PATTERNS.items():
    for m in re.finditer(pattern, text):
        if name == "card":
            if not luhn_check(m.group().replace(" ", "").replace("-", "")):
                continue
        print(f"{name}: {m.group()} ({m.start()}-{m.end()})")






