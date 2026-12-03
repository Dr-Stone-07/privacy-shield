import traceback

from document_pipeline import redact_document
from verify_pipeline import leftover_pii, pdf_metadata_is_empty

files = [
    "test_set/doc_02.pdf",
    "test_set/scanned_01.pdf",
    "test_set/images/doc_01_screenshot.png",
    "test_set/images/doc_02_photo.jpg",
    "test_set/images/doc_01_half.png"
]

failures = []

for file in files:

    print("\nProcessing:", file)

    try:

        result = redact_document(file)

        print("Mode:", result["mode"])
        print("Output:", result["output_path"])
        print("Pages:", result["pages"])

        print("Hidden information:")

        for item in result["hidden"]:
            print(item)

        # A check that can fail: the original must show items, the output must not
        before = len(leftover_pii(file))
        after = len(leftover_pii(result["output_path"]))

        print("Readable before:", before, "| after:", after)

        if before == 0:
            print("WARNING: the original shows nothing, so this test proves nothing")
            failures.append(file + " (test broken)")

        if after != 0:
            print("LEAK: private items are still readable in the output")
            failures.append(file + " (leak)")

        # PDF outputs must have empty metadata
        if result["output_path"].endswith(".pdf"):

            empty = pdf_metadata_is_empty(result["output_path"])

            print("PDF metadata empty:", empty)

            if not empty:
                failures.append(file + " (metadata)")

    except Exception:

        traceback.print_exc()
        failures.append(file + " (error)")


print("\n----- SUMMARY -----")

if failures:
    print("FAILED:")
    for failure in failures:
        print(" -", failure)
else:
    print("ALL FILES PASSED")