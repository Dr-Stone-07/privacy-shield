import os        # This import os imports Python's built-in OS module. 
                 #In this code this is used to create the previews folder automatically and recognize os.makedirs()
import pymupdf


def page_to_png(pdf_path, page_number, png_path, zoom=2):

    # Create the output folder if it doesn't exist
    folder = os.path.dirname(png_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    # Open the PDF
    doc = pymupdf.open(pdf_path)

    # Select the requested page
    page = doc[page_number]

    # Convert the page into a PNG image
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))

    # Save the PNG image
    pix.save(png_path)

    # Close the PDF
    doc.close()

    # Return the saved PNG path
    return png_path


# convert EVERY page of a PDF into its own PNG image
def pdf_to_pngs(pdf_path, png_folder, base_name, zoom=2):

    # Open the PDF only to count its pages, then close it
    doc = pymupdf.open(pdf_path)
    page_count = len(doc)
    doc.close()

    # The list of saved image paths (made fresh on every call)
    png_paths = []

    # One round for each page number: 0, 1, 2, ...
    for page_number in range(page_count):

        # Page numbers start at 0, but file names start at 1: page_1.png, page_2.png
        png_path = f"{png_folder}/{base_name}_page_{page_number + 1}.png"

        # Reuse the function above to render this one page
        page_to_png(pdf_path, page_number, png_path, zoom)

        # Remember the path of the image we just saved
        png_paths.append(png_path)

    # Return the list AFTER the loop, so every page is included
    return png_paths


# This block runs only when we run THIS file directly, not when it is imported
if __name__ == "__main__":

    # Convert all pages of the redacted PDF
    results = pdf_to_pngs(
        "redacted_files/doc_02_redacted.pdf", "previews", "doc_02", zoom=2
    )

    for path in results:
        print("Image saved:", path)