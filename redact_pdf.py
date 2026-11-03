import pymupdf
from pii_finder import find_pii

doc = pymupdf.open("test_set/doc_01.pdf")

# 1. Print original metadata
print("Original metadata:")
print(doc.metadata)

page = doc[0]

text = page.get_text()
results = find_pii(text)

for item in results:
    boxes = page.search_for(item["value"])

    for box in boxes:
        page.add_redact_annot(box, fill=(0, 0, 0))
        # page.add_redact_annot(box, fill=(0, 0, 0)) marks that box for redaction. 
        # An annotation is like a sticky note on the page. The text is still there at this

page.apply_redactions()
# This is the line that really removes the text under all marked boxes and paints them.
# It runs once, after all the marks.

# Clear metadata
doc.set_metadata({})
doc.del_xml_metadata()

# Print metadata after clearing
print("\nMetadata after clearing:")
print(doc.metadata)

# Save with garbage collection
doc.save("redacted_files/doc_01_redacted.pdf", garbage=4)

doc.close()
