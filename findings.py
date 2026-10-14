findings = []
findings.append({"type": "name", "value": "Nimal Test", "line": 1})
findings.append({"type": "phone", "value": "0771234567", "line": 2})
findings.append({"type": "email", "value": "nimal.test@example.com", "line": 3})

for item in findings:
    print(f"{item['type']}: {item['value']} (line {item['line']})")

print(len(findings))
print(findings[0]["line"])