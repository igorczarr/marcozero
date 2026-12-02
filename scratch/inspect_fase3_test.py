with open('tests/test_fase3_flow.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("test_fase3_flow length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
