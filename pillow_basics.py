import os
from PIL import Image, ImageDraw

image_path = "test_set/images/doc_01_screenshot.png"

# Create previews folder
os.makedirs("previews", exist_ok=True)

# Open the screenshot
img = Image.open(image_path)

# Print image information
print("Image size:", img.size)
print("Image mode:", img.mode)

# Convert image to grayscale
gray_img = img.convert("L")

# Save grayscale image
gray_img.save("previews/doc_01_gray.png")


# Draw a black rectangle over the phone number
# Replace these values with coordinates from Paint
x0, y0, x1, y1 = 170, 238, 274, 253

# Small margin around the phone number
margin = 3

# Open original image again
boxed_img = img.convert("RGB")

# Create drawing object
draw = ImageDraw.Draw(boxed_img)

# Draw black rectangle
draw.rectangle(
    (x0 - margin, y0 - margin,
     x1 + margin, y1 + margin),
    fill=(0, 0, 0)
)

# Save the boxed image
boxed_img.save("previews/doc_01_boxed.png")

print("Images saved successfully!")

