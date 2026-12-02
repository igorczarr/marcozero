with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\empiricus_carteira_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()
print(f"Total lines: {len(lines)}")

m1_idx = None
m2_idx = None
m3_idx = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        if m1_idx is None: m1_idx = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        if m2_idx is None: m2_idx = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        if m3_idx is None: m3_idx = i

print(f"Line indices: M1={m1_idx}, M2={m2_idx}, M3={m3_idx}")

header_text = "\n".join(lines[:m1_idx]).strip()
m1_text = "\n".join(lines[m1_idx:m2_idx]).strip()
m2_text = "\n".join(lines[m2_idx:m3_idx]).strip()
m3_text = "\n".join(lines[m3_idx:]).strip()

print(f"Header: {len(header_text)} chars")
print(f"M1: {len(m1_text)} chars")
print(f"M2: {len(m2_text)} chars")
print(f"M3: {len(m3_text)} chars")
print(f"Total body_text (Header + M1): {len(header_text) + 2 + len(m1_text)} chars")
print(f"Total study_text (M2): {len(m2_text)} chars")
print(f"Total practical_implementation (M3): {len(m3_text)} chars")
