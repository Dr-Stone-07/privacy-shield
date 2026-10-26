import re
from luhn import luhn_check

PATTERNS = {
    "phone": r"\+\d{2}[ -]?\d{2}[ -]?\d{3}[ -]?\d{4}\b|\(?\b0\d(?:[)\s.-]{0,2}\d){8}\b", 
    "email": r"[\w.+]+@[\w.]+\w", 
    "nic": r"\b\d{9}[VvXx]\b|\b\d{12}\b",
    "card": r"\b\d(?:[ -]?\d){12,18}\b"
}

def find_pii(text):
    results = []
    for name, pattern in PATTERNS.items():
        for m in re.finditer(pattern, text):
            if name == "card":
                if not luhn_check(m.group().replace(" ", "").replace("-", "")):
                    continue
            results.append({"type": name, "value": m.group(), "start": m.start(), "end": m.end()})
    return results

if __name__ == "__main__":
    with open("test_set/doc_01.txt", "r", encoding="utf-8") as f:
        text = f.read()

    results = find_pii(text)
    for result in results:
        print(result)








