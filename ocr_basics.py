from rapidocr import RapidOCR

# Image paths
image_path = "test_set/images/doc_01_screenshot.png"
gray_path = "previews/doc_01_gray.png"

# Create OCR engine
engine = RapidOCR()

# Run OCR on original screenshot
result = engine(image_path)

# Print OCR processing time
print("OCR time:", result.elapse, "seconds")

# Print detected text, confidence scores and boxes
if result.boxes is not None:

    print("\nDetected lines:", len(result.txts))

    for text, score, box in zip(
        result.txts, result.scores, result.boxes
    ):
        print("\nText:", text)
        print("Score:", round(score, 2))
        print("Box:", box)

else:
    print("No text detected.")


# Save OCR visualization
if result.boxes is not None:
    result.vis("previews/doc_01_ocr.png")
    print("\nOCR visualization saved.")


# Run OCR with word-level boxes
word_result = engine(image_path, return_word_box=True)

print("\nWORD-LEVEL RESULTS")

target_phone = "0711112222"

if word_result.word_results:

    for line in word_result.word_results:

        for text, score, box in line:
            print(
                "Word:", text,
                "| Score:", round(score, 2),
                "| Box:", box
            )

    # Search for the phone number
    for line in word_result.word_results:

        line_digits = "".join(
            char
            for text, score, box in line
            for char in text
            if char.isdigit()
        )

        if target_phone in line_digits:
            print("\nPhone number found:", target_phone)

            for text, score, box in line:
                print("Related word:", text)
                print("Word box:", box)

else:
    print("No word-level results found.")


# Run OCR on grayscale image
gray_result = engine(gray_path)

print("\nGRAYSCALE OCR")
print("OCR time:", gray_result.elapse, "seconds")

if result.txts == gray_result.txts:
    print("Original and grayscale OCR text are the same.")
else:
    print("Original and grayscale OCR text are different.")

    print("Original:", result.txts)
    print("Grayscale:", gray_result.txts)
