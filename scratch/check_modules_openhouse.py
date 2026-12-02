with open('scratch/openhouse_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m1_start = None
m2_start = None
m3_start = None

for i, l in enumerate(lines):
    if 'MÓDULO 1 — TRANSCRIÇÃO' in l:
        m1_start = i
    elif 'MÓDULO 2 — DEBRIEFING' in l:
        m2_start = i
    elif 'MÓDULO 3 — EXTRAÇÃO' in l:
        m3_start = i

print(f"m1_start: {m1_start}, m2_start: {m2_start}, m3_start: {m3_start}, total lines: {len(lines)}")

m1_lines = lines[m1_start:m2_start]
m2_lines = lines[m2_start:m3_start]
m3_lines = lines[m3_start:]

print(f"M1 text len: {len(chr(10).join(m1_lines))}")
print(f"M2 text len: {len(chr(10).join(m2_lines))}")
print(f"M3 text len: {len(chr(10).join(m3_lines))}")
print("M1 first 3 lines:", m1_lines[:3])
print("M1 last 3 lines:", m1_lines[-3:])
print("M2 first 3 lines:", m2_lines[:3])
print("M2 last 3 lines:", m2_lines[-3:])
print("M3 first 3 lines:", m3_lines[:3])
print("M3 last 3 lines:", m3_lines[-3:])
