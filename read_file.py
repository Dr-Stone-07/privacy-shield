with open("sample.txt", "r", encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):
        print(number, line.strip(), len(line.strip()))