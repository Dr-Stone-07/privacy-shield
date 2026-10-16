import re

text = "NIC 123456789V and 200012345678 and old 987654321x. Phone 0771234567."

print(re.findall(r"\b\d{9}[VvXx]\b|\b\d{12}\b", text))

# Explanation......
# \b is a word edge. It matches a position, not a character.
# \b\d{12}\b means 12 digits, like 200012345678.
# | is 'or': the left pattern or the right pattern.
# [VvXx] means one character: V, v, X, or x.
