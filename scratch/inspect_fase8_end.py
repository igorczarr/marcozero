with open('tests/test_fase8_journey.py', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()
for i in range(20, len(lines)):
    print(f"{i+1}: {lines[i]}")
