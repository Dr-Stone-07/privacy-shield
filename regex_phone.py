import re

text = "Call 0771234567 or 077 123 4567 or 077-123-4567 or 071 987 6543. Room 42."

print(re.findall(r"\d{3}[ -]?\d{3}[ -]?\d{4}", text))      

# Examples
# [ab]	one character: either a or b
# [ -]	one character: either a space or a dash
# ?	the thing before it is optional

