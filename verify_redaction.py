import pymupdf
import json


# Extract text from a PDF
def pdf_text(path):
    doc = pymupdf.open(path)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    return text


# Load labels from JSON
with open("test_set/doc_01.json", "r", encoding="utf-8") as f:
    labels = json.load(f)


# Check the redacted PDF
redacted_text = pdf_text("redacted_files/doc_01_redacted.pdf")

print("Checking redacted PDF:\n")

for item in labels:
    if item["type"] != "name":

        value = item["value"]

        if value.casefold() in redacted_text.casefold():
            print("LEAK:", item["type"], value)
        else:
            print("SAFE:", item["type"], value)


# Check the original PDF
original_text = pdf_text("test_set/doc_01.pdf")

print("\nChecking original PDF:\n")

for item in labels:
    if item["type"] != "name":

        value = item["value"]

        if value.casefold() in original_text.casefold():
            print("LEAK:", item["type"], value)
        else:
            print("SAFE:", item["type"], value)
