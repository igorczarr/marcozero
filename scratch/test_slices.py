with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\oxford_48_raw.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

m1_line = None
m2_line = None
m3_line = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        m1_line = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        m2_line = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        m3_line = i

print(f"Indices: M1={m1_line}, M2={m2_line}, M3={m3_line}")

header_text = "".join(lines[:m1_line]).strip()
m1_text = "".join(lines[m1_line:m2_line]).strip()
m2_text = "".join(lines[m2_line:m3_line]).strip()
m3_text = "".join(lines[m3_line:]).strip()

print(f"Header: {len(header_text)} chars")
print(f"M1: {len(m1_text)} chars")
print(f"M2: {len(m2_text)} chars")
print(f"M3: {len(m3_text)} chars")

# Combine header + M1 for body_text
body_text = header_text + "\n\n" + m1_text
print(f"Total body_text: {len(body_text)} chars")
print(f"Total study_text (M2): {len(m2_text)} chars")
print(f"Total practical_implementation (M3): {len(m3_text)} chars")
