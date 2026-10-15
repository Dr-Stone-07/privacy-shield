import re       #import re loads Python’s regex tool. It is built in

text = "Call 0771234567 or 0112345678 today. Room 42, floor 3."
pattern = r"\d{10}"     # pattern = r"\d{10}" is the shape: “exactly 10 digits”. The r before the quotes makes it a raw string.
                        # Python then keeps the backslash \ as it is. Without r, \d can cause errors or warnings. Always use r"..." for regex.

matches = re.findall(pattern, text)       # This finds all pieces that match, and gives back a list of texts.
print(matches)