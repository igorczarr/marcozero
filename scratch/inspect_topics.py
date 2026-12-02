import re

with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\oxford_48_raw.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")

m1_idx = None
m2_idx = None
m3_idx = None

for i, line in enumerate(lines):
    if "MÓDULO 1" in line.upper() or "MODULO 1" in line.upper():
        if m1_idx is None: m1_idx = i
    elif "MÓDULO 2" in line.upper() or "MODULO 2" in line.upper():
        if m2_idx is None: m2_idx = i
    elif "MÓDULO 3" in line.upper() or "MODULO 3" in line.upper():
        if m3_idx is None: m3_idx = i

print(f"M1: line {m1_idx}, M2: line {m2_idx}, M3: line {m3_idx}")

# List topic lines in Módulo 2 and Módulo 3
print("\n--- Topics in M2 ---")
for i in range(m2_idx, m3_idx):
    line = lines[i].strip()
    if re.match(r'^\d+\.\s+', line):
        print(f"Line {i+1}: {line[:80]}")

print("\n--- Topics in M3 ---")
for i in range(m3_idx, len(lines)):
    line = lines[i].strip()
    if re.match(r'^\d+\.\s+', line):
        print(f"Line {i+1}: {line[:80]}")
