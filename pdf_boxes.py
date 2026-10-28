import pymupdf
from pii_finder import find_pii

doc = pymupdf.open("test_set/doc_01.pdf")
page = doc[0]     # the first page (positions start at 0)

text = page.get_text()     # the text of page 1
results = find_pii(text)   # a list of dictionaries: type, value, start, end

for item in results:
    boxes = page.search_for((item["value"]))
    # search_for gives a LIST of boxes: one for every place where this text appears.
    # The list is empty if the text is not on the page.

    if len(boxes) == 0:
        print("NOT FOUND")

    else:
        for box in boxes:
            print(f"{item['type']}, {item['value']}, {len(boxes)}")
            print("box:", box)
            # Rect(x0, y0, x1, y1): the top-left and bottom-right corners.
            # The page origin is the top-left, and y grows DOWNWARD.

doc.close()
