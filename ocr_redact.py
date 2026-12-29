import os
from rapidocr import RapidOCR
from pii_finder import find_pii
from PIL import Image, ImageDraw


# The OCR engine is created the first time it is needed, not when this file is imported.
# Loading the models takes a few seconds, and we do not want to delay the window.
engine = None

def get_engine():

    # global means, change the engine variable at the top of the file,
    # not a new variable inside this function
    global engine

    if engine is None:
        engine = RapidOCR()

    return engine


# 1. Extract words and their bounding boxes
def ocr_words(image_path):

    result = get_engine()(image_path, return_word_box=True)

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
# types: a set like {"phone", "email"}, or None for all types.
def redact_image(image_path, output_path, margin=3, types=None):

    words = ocr_words(image_path)

    text, spans = build_text(words)

    results = find_pii(text, types)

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

            # Do not print the value: logs must not contain private data
            print("WARNING: Text position mismatch for type:", pii_type)
            continue

        # Find overlapping words
        hit_words = []

        for word, (s, e) in zip(words, spans):

            if s < end and e > start:
                hit_words.append(word)

        if not hit_words:

            print("WARNING: No matching OCR words for type:", pii_type)
            continue

        # Get bounding boxes
        hit_boxes = [word["box"] for word in hit_words]

        x0 = min(box[0] for box in hit_boxes)
        y0 = min(box[1] for box in hit_boxes)
        x1 = max(box[2] for box in hit_boxes)
        y1 = max(box[3] for box in hit_boxes)

        # Work out the painted rectangle once (margin added, kept inside the image)
        paint_box = [
            max(0, x0 - margin),
            max(0, y0 - margin),
            min(img.width - 1, x1 + margin),
            min(img.height - 1, y1 + margin)
        ]

        # Draw black rectangle
        draw.rectangle(tuple(paint_box), fill=(0, 0, 0))

        # Store information about the redacted item
        hidden.append({
            "type": pii_type,
            "value": value,
            "page": 0,                                    # images have one page
            "words": [word["text"] for word in hit_words],
            "box": paint_box                              # the area we really painted
        })

    # Create the output folder if it does not exist
    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    # Save redacted image
    img.save(output_path)

    # Return both the saved path and the list of what was hidden
    return output_path, hidden


# 4. Run test only when this file is executed directly
if __name__ == "__main__":

    output_path, hidden = redact_image(
        "test_set/images/doc_01_screenshot.png",
        "previews/doc_01_ocr_redacted.png"
    )

    print("\nRedacted image saved:", output_path)
    print("\nRedacted information:")

    for item in hidden:

        print(
            f'{item["type"]} {item["value"]} '
            f'-> page {item["page"]} '
            f'-> words: {item["words"]} '
            f'-> box: {item["box"]}'
        )