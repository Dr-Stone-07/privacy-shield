import re

text = "Call 0771234567 or 077 123 4567 today."

for m in re.finditer(r"\d{3}[ -]?\d{3}[ -]?\d{4}", text):
    print(f"phone: {m.group()} ({m.start()}-{m.end()})")


# re.findall gives only the texts it found. 
# re.finditer gives more: the text and where it is (start and end).