import os
import tempfile
import pymupdf

from PIL import Image, ImageOps

from redact_pdf import redact_pdf
from ocr_redact import redact_image


# NEW: return a path we can really write to.
# If the old file exists and is open in another program (Windows locks it),
# use name_1, name_2, ... instead of crashing.
def free_output_path(path):

    base, extension = os.path.splitext(path)

    candidate = path
    number = 0

    while True:

        # A name that does not exist is free
        if not os.path.exists(candidate):
            return candidate

        # An old file we can delete is free to overwrite
        try:
            os.remove(candidate)
            return candidate

        # The old file is locked: try the next name
        except PermissionError:
            number += 1
            candidate = f"{base}_{number}{extension}"


# Check whether a PDF contains selectable text
def pdf_has_text(path, min_chars=20):

    doc = pymupdf.open(path)

    try:

        for page in doc:

            if len(page.get_text().strip()) < min_chars:
                return False

        return True

    finally:
        doc.close()


# Convert PDF pages into PNG images
def pdf_to_pngs(pdf_path, output_folder="previews", zoom=2):

    os.makedirs(output_folder, exist_ok=True)

    doc = pymupdf.open(pdf_path)

    pages = []

    try:

        for page_number, page in enumerate(doc):

            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(zoom, zoom)
            )

            filename = (
                f"{os.path.splitext(os.path.basename(pdf_path))[0]}"
                f"_page_{page_number + 1}.png"
            )

            # CHANGED: use a free path, in case an image viewer holds the old PNG
            png_path = free_output_path(
                os.path.join(output_folder, filename)
            )

            pix.save(png_path)

            pages.append(png_path)

    finally:
        doc.close()

    return pages


# Convert image redaction results into the common format
# unit: "px" = pixels of the saved page image, "pt" = PDF points
def format_hidden(items, page_number, unit="px"):

    hidden = []

    for item in items:

        hidden.append({
            "type": item["type"],
            "value": item["value"],
            "page": page_number,
            "box": item["box"],
            "unit": unit
        })

    return hidden


# Clear metadata from an image based PDF
def clear_pdf_metadata(pdf_path):

    clean_path = pdf_path + ".clean.pdf"

    doc = pymupdf.open(pdf_path)

    try:

        doc.set_metadata({})
        doc.del_xml_metadata()

        doc.save(clean_path, garbage=4)

    finally:
        doc.close()

    # CHANGED: never leave the temporary .clean.pdf behind, even if the replace fails
    try:
        os.replace(clean_path, pdf_path)

    finally:
        if os.path.exists(clean_path):
            os.remove(clean_path)


# Build a PDF from redacted PNG images
def images_to_pdf(image_paths, output_path):

    images = []

    try:

        for path in image_paths:

            img = Image.open(path).convert("RGB")
            images.append(img)

        if not images:
            raise ValueError("No images to create PDF")

        images[0].save(
            output_path,
            save_all=True,
            append_images=images[1:],
            resolution=144
        )

    finally:

        for img in images:
            img.close()

    # Remove any PDF metadata
    clear_pdf_metadata(output_path)


# Main document processing function
def redact_document(path, out_folder="redacted_files"):

    os.makedirs(out_folder, exist_ok=True)

    filename = os.path.basename(path)

    name, extension = os.path.splitext(filename)

    extension = extension.lower()

    hidden = []
    pages = []

    # IMAGE FILES: PNG, JPG, JPEG
    if extension in [".png", ".jpg", ".jpeg"]:

        # CHANGED: free output path
        output_path = free_output_path(
            os.path.join(out_folder, name + "_redacted.png")
        )

        # Correct image orientation before OCR
        with tempfile.TemporaryDirectory() as folder:

            corrected_path = os.path.join(
                folder,
                "corrected.png"
            )

            with Image.open(path) as img:

                img = ImageOps.exif_transpose(img)
                img.convert("RGB").save(corrected_path)

            # Unpack both returned values
            redacted_path, items = redact_image(
                corrected_path,
                output_path
            )

        hidden = format_hidden(items, 0, "px")

        pages = [redacted_path]

        return {
            "mode": "image",
            "output_path": redacted_path,
            "pages": pages,
            "hidden": hidden
        }


    # PDF FILES
    elif extension == ".pdf":

        # CHANGED: free output path
        output_path = free_output_path(
            os.path.join(out_folder, name + "_redacted.pdf")
        )

        # TEXT-BASED PDF
        if pdf_has_text(path):

            output_path, hidden = redact_pdf(
                path,
                output_path
            )

            # redact_pdf boxes are in PDF points
            for item in hidden:
                item["unit"] = "pt"

            pages = pdf_to_pngs(output_path)

            mode = "text"


        # SCANNED PDF
        else:

            mode = "ocr"

            os.makedirs("previews", exist_ok=True)

            with tempfile.TemporaryDirectory() as folder:

                doc = pymupdf.open(path)

                redacted_pages = []

                try:

                    for page_number, page in enumerate(doc):

                        # Render PDF page into a temporary PNG
                        pix = page.get_pixmap(
                            matrix=pymupdf.Matrix(2, 2)
                        )

                        temp_path = os.path.join(
                            folder,
                            f"page_{page_number + 1}.png"
                        )

                        pix.save(temp_path)

                        # Redact the rendered page
                        # CHANGED: free output path
                        redacted_path = free_output_path(
                            os.path.join(
                                "previews",
                                f"{name}_page_{page_number + 1}_redacted.png"
                            )
                        )

                        # Unpack both returned values
                        redacted_path, items = redact_image(
                            temp_path,
                            redacted_path
                        )

                        # Add page number to every hidden item.
                        # The boxes are pixels of the saved page images in "pages".
                        hidden.extend(
                            format_hidden(items, page_number, "px")
                        )

                        redacted_pages.append(redacted_path)

                finally:
                    doc.close()

                # Build output PDF from redacted images
                images_to_pdf(
                    redacted_pages,
                    output_path
                )

                pages = redacted_pages


        return {
            "mode": mode,
            "output_path": output_path,
            "pages": pages,
            "hidden": hidden
        }


    # UNSUPPORTED FILE
    else:

        raise ValueError("Unsupported file type")


# Test only when this file is executed directly
if __name__ == "__main__":

    result = redact_document("test_set/doc_02.pdf")

    print("\nDocument processing result:")

    print("Mode:", result["mode"])
    print("Output:", result["output_path"])
    print("Pages:", result["pages"])

    print("\nHidden information:")

    for item in result["hidden"]:
        print(item)