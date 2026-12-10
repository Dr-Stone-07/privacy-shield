import pymupdf

from document_pipeline import redact_document
from pii_finder import find_pii


# The types of private items that can still be read in a text PDF
def readable_types(pdf_path):

    doc = pymupdf.open(pdf_path)

    try:
        text = "".join(page.get_text() for page in doc)
    finally:
        doc.close()

    return {item["type"] for item in find_pii(text)}


before = readable_types("test_set/doc_02.pdf")
print("Readable before:", sorted(before))

# Test 1: hide phones only. Everything else must stay readable.
result = redact_document("test_set/doc_02.pdf", types={"phone"})
after = readable_types(result["output_path"])
print("Hide phones only -> still readable:", sorted(after))
assert "phone" not in after, "a phone is still readable"
assert after == before - {"phone"}, "other types were hidden by mistake"

# Test 2: hide every type. Nothing must stay readable.
result = redact_document(
    "test_set/doc_02.pdf",
    types={"phone", "email", "card", "nic"}
)
after = readable_types(result["output_path"])
print("Hide all four types -> still readable:", sorted(after))
assert after == set(), "something is still readable"

# Test 3: an empty choice must be refused
try:
    redact_document("test_set/doc_02.pdf", types=set())
    raise SystemExit("FAIL: an empty choice was accepted")
except ValueError:
    print("Empty choice refused: OK")

print("\nALL TYPE TESTS PASSED")