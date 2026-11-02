import pymupdf
from pii_finder import find_pii

doc = pymupdf.open("test_set/doc_01.pdf")
page = doc[0]     

text = page.get_text()     
results = find_pii(text)   

for item in results:
    boxes = page.search_for((item["value"]))
    for box in boxes:
        page.add_redact_annot(box, fill=(0, 0, 0)) 
        # page.add_redact_annot(box, fill=(0, 0, 0)) marks that box for redaction. 
        # An annotation is like a sticky note on the page. The text is still there at this point. 
        # fill=(0, 0, 0) is the color of the box: red, green, and blue, each from 0 to 1. (0, 0, 0) is black.

page.apply_redactions() 
# This is the line that really removes the text under all marked boxes and paints them.
# It runs once, after all the marks.

doc.save("redacted_files/doc_01_redacted.pdf")

doc.close()
