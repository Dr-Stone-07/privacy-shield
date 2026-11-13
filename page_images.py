import os        # This import os imports Python's built-in OS module. 
                 #In this code this is used to create the previews folder automatically and recognize os.makedirs()
import pymupdf


def page_to_png(pdf_path, page_number, png_path, zoom=2):

    # Create the output folder if it doesn't exist
    os.makedirs(os.path.dirname(png_path), exist_ok=True)

    # Open the PDF
    doc = pymupdf.open("redacted_files/doc_01_redacted.pdf")

    # Select the requested page
    page = doc[page_number]

    # Convert the page into a PNG image
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))

    # Save the PNG image
    pix.save("previews/doc_01_page_1.png")

    # Close the PDF
    doc.close()

    # Return the saved PNG path
    return png_path


# Convert page 0 of the redacted PDF
result = page_to_png(
"redacted_files/doc_01_redacted.pdf",0,"previews/doc_01_page_1.png",zoom=2
)

print("Image saved:", result)
