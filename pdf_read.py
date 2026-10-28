import pymupdf  # PyMuPDF: the library that opens PDFs

doc = pymupdf.open("test_set/doc_01.pdf")    # open the whole PDF
print(len(doc))    # how many pages it has

for page in doc:
    text = page.get_text()
    print(page.number, text)

doc.close()
