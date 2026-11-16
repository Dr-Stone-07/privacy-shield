from rapidocr import RapidOCR
from pii_finder import find_pii
from PIL import Image, ImageDraw


# Create OCR engine
engine = RapidOCR()


# 1. Extract words and their bounding boxes
def ocr_words(image_path):

    result = engine(image_path, return_word_box=True)

    words = []

    if not result.word_results:
        return []

    for line_number, line in enumerate(result.word_results):

        for text, score, box in line:

            x_values = [point[0] for point in box]
            y_values = [point[1] for point in box]

            rectangle = [
                int(round(min(x_values))),
                int(round(min(y_values))),
                int(round(max(x_values))),
                int(round(max(y_values)))
            ]

            words.append({
                "text": text,
                "line": line_number,
                "box": rectangle
            })

    return words


# 2. Build text and word positions
def build_text(words):

    text = ""
    spans = []
    previous_line = None

    for word in words:

        if previous_line is not None:

            if word["line"] == previous_line:
                text += " "
            else:
                text += "\n"

        start = len(text)

        text += word["text"]

        end = len(text)

        spans.append((start, end))

        previous_line = word["line"]

    return text, spans


# 3. Redact sensitive information from an image
def redact_image(image_path, output_path, margin=3):

    words = ocr_words(image_path)

    text, spans = build_text(words)

    results = find_pii(text)

    img = Image.open(image_path).convert("RGB")

    draw = ImageDraw.Draw(img)

    hidden = []

    for item in results:

        start = item["start"]
        end = item["end"]

        value = item["value"]
        pii_type = item["type"]

        # Check text positions
        if text[start:end] != value:

            print("WARNING: Text position mismatch:", value)
            continue

        # Find overlapping words
        hit_words = []

        for word, (s, e) in zip(words, spans):

            if s < end and e > start:
                hit_words.append(word)

        if not hit_words:

            print("WARNING: No matching OCR words:", value)
            continue

        # Get bounding boxes
        hit_boxes = [word["box"] for word in hit_words]

        x0 = min(box[0] for box in hit_boxes)
        y0 = min(box[1] for box in hit_boxes)
        x1 = max(box[2] for box in hit_boxes)
        y1 = max(box[3] for box in hit_boxes)

        # Draw black rectangle
        draw.rectangle(
            (
                max(0, x0 - margin),
                max(0, y0 - margin),
                min(img.width - 1, x1 + margin),
                min(img.height - 1, y1 + margin)
            ),
            fill=(0, 0, 0)
        )

        # Store information about the redacted item
        hidden.append({
            "type": pii_type,
            "value": value,
            "words": [word["text"] for word in hit_words],
            "box": [x0, y0, x1, y1]
        })

    # Save redacted image
    img.save(output_path)

    return hidden


# 4. Run test only when this file is executed directly
if __name__ == "__main__":

    hidden = redact_image(
        "test_set/images/doc_01_screenshot.png",
        "previews/doc_01_ocr_redacted.png"
    )

    print("\nRedacted information:")

    for item in hidden:

        print(
            f'{item["type"]} {item["value"]} '
            f'-> words: {item["words"]} '
            f'-> box: {item["box"]}'
        )
