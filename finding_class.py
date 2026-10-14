class Finding:
    def __init__(self, kind, value, line):
        self.kind = kind
        self.value = value
        self.line = line

    def describe(self):
        return f"{self.kind}: {self.value} (line {self.line})"

f1 = Finding("name", "Nimal Test", 1)
f2 = Finding("phone", "0771234567", 2)
f3 = Finding("email", "nimal.test@example.com", 3)

for finding in [f1, f2, f3]:
    print(finding.describe())
