def count_lines(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            number = len(f.readlines())
            print(f"{path} has {number} lines")
    except FileNotFoundError:
        print(f"Sorry, I cannot find the file: {path}")


count_lines("missing.txt")
count_lines("sample.txt")