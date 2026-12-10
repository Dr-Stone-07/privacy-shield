import os
import pymupdf
from pii_finder import find_pii


# Redact every page of a PDF and save the result as a NEW file.
# types: a set like {"phone", "email"}, or None for all types.
def redact_pdf(input_path, output_path, types=None):

    # Create the output folder if it does not exist
    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    doc = pymupdf.open(input_path)

    hidden = []

    try:

        # Every page, not only the first one
        for page in doc:

            text = page.get_text()
            results = find_pii(text, types)       # CHANGED: pass the chosen types

            for item in results:

                boxes = page.search_for(item["value"])

                if len(boxes) == 0:
                    # Do not print the value: logs must not contain private data
                    print("WARNING: not found on page", page.number, "type:", item["type"])
                    continue

                for box in boxes:

                    # Mark the box. The text is still there until apply_redactions()
                    page.add_redact_annot(box, fill=(0, 0, 0))

                    hidden.append({
                        "type": item["type"],
                        "value": item["value"],
                        "page": page.number,
                        "box": [round(box.x0, 2), round(box.y0, 2),
                                round(box.x1, 2), round(box.y1, 2)]
                    })

            # Really remove the text under every mark of THIS page. Once per page.
            page.apply_redactions()

        # Clear metadata (author, creator, dates)
        doc.set_metadata({})
        doc.del_xml_metadata()

        # Save to a new file, with unused parts of the file removed
        doc.save(output_path, garbage=4)

    finally:
        doc.close()

    return output_path, hidden


# Test only when this file is executed directly
if __name__ == "__main__":

    output_path, hidden = redact_pdf(
        "test_set/doc_02.pdf",
        "redacted_files/doc_02_redacted.pdf"
    )

    print("Saved:", output_path)
    print("Items hidden:", len(hidden))

    for item in hidden:
        print(item["type"], "page", item["page"], item["box"])