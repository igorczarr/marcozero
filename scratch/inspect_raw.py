import re

with open('scratch/cold_sweat_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)} chars")

pos_m1 = text.find('MÓDULO 1 — TRANSCRIÇÃO')
pos_m2 = text.find('MÓDULO 2 — ESTUDO E DEBRIEFING')
pos_m3 = text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO')

print(f"pos_m1: {pos_m1}")
print(f"pos_m2: {pos_m2}")
print(f"pos_m3: {pos_m3}")

if pos_m1 != -1 and pos_m2 != -1 and pos_m3 != -1:
    print(f"Intro: {len(text[:pos_m1])} chars")
    print(f"M1: {len(text[pos_m1:pos_m2])} chars")
    print(f"M2: {len(text[pos_m2:pos_m3])} chars")
    print(f"M3: {len(text[pos_m3:])} chars")

m2_text = text[pos_m2:pos_m3]
print("\n--- M2 Headings ---")
for line in m2_text.splitlines()[:100]:
    if re.match(r'^(#+\s+|\d+\.\s+|SEÇÃO\s+)', line.strip()):
        print(line[:80])

m3_text = text[pos_m3:]
print("\n--- M3 Headings ---")
for line in m3_text.splitlines()[:100]:
    if re.match(r'^(#+\s+|\d+\.\s+|SEÇÃO\s+)', line.strip()):
        print(line[:80])
