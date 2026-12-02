import re

with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\empiricus_carteira_raw.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

m3_idx = 1848

print("Topics in M3:")
for i in range(m3_idx, len(lines)):
    line = lines[i].strip()
    if re.match(r'^\d+\.\s+', line):
        print(f"Line {i+1}: {line[:80]}")
