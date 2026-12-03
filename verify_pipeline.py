import os
import tempfile
import pymupdf

from PIL import Image, ImageOps

from ocr_redact import ocr_words, build_text
from pii_finder import find_pii
from document_pipeline import pdf_has_text


# Read an image with OCR and return the private items still readable in it
def ocr_pii_of_image(image_path):

    with tempfile.TemporaryDirectory() as folder:

        fixed_path = os.path.join(folder, "fixed.png")

        # Fix the rotation first, the same way the pipeline does
        with Image.open(image_path) as img:
            ImageOps.exif_transpose(img).convert("RGB").save(fixed_path)

        text, _ = build_text(ocr_words(fixed_path))

    return find_pii(text)


# Return the private items that can still be read in a file
def leftover_pii(path):

    extension = os.path.splitext(path)[1].lower()

    # Images: read them with OCR
    if extension in [".png", ".jpg", ".jpeg"]:
        return ocr_pii_of_image(path)

    # PDFs: use the text layer, or OCR if the pages are pictures
    found = []

    has_text = pdf_has_text(path)

    doc = pymupdf.open(path)

    try:

        for page in doc:

            if has_text:
                found.extend(find_pii(page.get_text()))

            else:
                with tempfile.TemporaryDirectory() as folder:

                    png = os.path.join(folder, "page.png")

                    page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(png)

                    found.extend(ocr_pii_of_image(png))

    finally:
        doc.close()

    return found


# True if the PDF carries no author, creator, or date information
def pdf_metadata_is_empty(path):

    doc = pymupdf.open(path)

    try:
        meta = doc.metadata
    finally:
        doc.close()

    for key in ["title", "author", "subject", "keywords",
                "creator", "producer", "creationDate", "modDate"]:

        if meta.get(key):
            return False

    return True