import re

with open('scratch/cold_sweat_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m2 = text.find('MÓDULO 2 — ESTUDO E DEBRIEFING')
pos_m3 = text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO')

m2_text = text[pos_m2:pos_m3]
m3_text = text[pos_m3:]

print("=== M2 Sections ===")
for line in m2_text.splitlines():
    line_s = line.strip()
    if re.match(r'^\d+\.\s+', line_s) or line_s.startswith('#'):
        print(line_s)

print("\n=== M3 Sections ===")
for line in m3_text.splitlines():
    line_s = line.strip()
    if re.match(r'^\d+\.\s+', line_s) or line_s.startswith('#'):
        print(line_s)
