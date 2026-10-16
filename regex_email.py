import re

text = "Mail sam@site.com. Also kamal_99@mail.co.lk, test.123@hotmail.com and a@b.co.uk."

print(re.findall(r"[\w.]+@[\w.]+\w", text))

# Explanation......
# [\w.]+ is one or more word characters (letters, digits, or underscores) or dots
# @	is literal @ symbol
# \w+ is one or more letters or digits.
# \. is a real dot.
# \w+ is the ending, like com or lk.