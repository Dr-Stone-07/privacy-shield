import re
from luhn import luhn_check

PATTERNS = {
    "phone": r"\+\d{2}[ -]?\d{2}[ -]?\d{3}[ -]?\d{4}\b|\(?\b0\d(?:[)\s.-]{0,2}\d){8}\b", 
    "email": r"[\w.+]+@[\w.]+\w", 
    "nic": r"\b\d{9}[VvXx]\b|\b\d{12}\b",
    "card": r"\b\d(?:[ -]?\d){12,18}\b"
}

# Check that the chosen types are valid. types=None means "all types".
def check_types(types):

    if types is None:
        return

    if len(types) == 0:
        raise ValueError("Choose at least one type")

    unknown = set(types) - set(PATTERNS)

    if unknown:
        raise ValueError("Unknown type: " + ", ".join(sorted(unknown)))


# find_pii now takes an optional set of types, like {"phone", "email"}
def find_pii(text, types=None):

    check_types(types)

    results = []  # the list we will return (made fresh on every call)

    for name, pattern in PATTERNS.items():  # one round for each type

        # NEW: skip the types the user did not choose
        if types is not None and name not in types:
            continue

        for m in re.finditer(pattern, text):  # one round for each match of that pattern

            if name == "card":
                # A card that fails Luhn is skipped. This removes many false alarms.
                if not luhn_check(m.group().replace(" ", "").replace("-", "")):
                    continue

            # Save the finding. start and end tell us WHERE it is in the text.
            results.append({"type": name, "value": m.group(), "start": m.start(), "end": m.end()})

    return results  # after both loops, so ALL chosen types are searched








