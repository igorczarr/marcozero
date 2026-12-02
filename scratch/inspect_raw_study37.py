with open('scratch/partners_in_venture_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)}")
lines = text.splitlines()
print(f"Total lines: {len(lines)}")
print("First 15 lines:")
for l in lines[:15]:
    print("  ", l)

print("\nLast 25 lines:")
for l in lines[-25:]:
    print("  ", l)
