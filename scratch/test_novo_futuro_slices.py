import re

with open('scratch/novo_futuro_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m1 = text.find('MÓDULO 1 — TRANSCRIÇÃO')
pos_m2 = text.find('MÓDULO 2 — ESTUDO E DEBRIEFING')
pos_m3 = text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO')

m3_text = text[pos_m3:]
m3_lines = m3_text.splitlines()

def get_m3_section_range(start_title_regex, end_title_regex=None):
    in_section = False
    collected = []
    for line in m3_lines:
        if re.match(start_title_regex, line.strip()):
            in_section = True
        elif end_title_regex and in_section and re.match(end_title_regex, line.strip()):
            break
        if in_section:
            collected.append(line)
    return "\n".join(collected).strip()

m3_intro_lines = []
for line in m3_lines:
    if re.match(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', line.strip()):
        break
    m3_intro_lines.append(line)
m3_intro = "\n".join(m3_intro_lines).strip()

d3790_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3790_text = m3_intro + "\n\n" + d3790_body if m3_intro else d3790_body

d3791_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+LINHA EDITORIAL')
d3792_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3793_text = get_m3_section_range(r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+COMPARAÇÃO COM AS CARTAS')

d3794_part1 = get_m3_section_range(r'^5\.\s+LINHA EDITORIAL', r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3794_part2 = get_m3_section_range(r'^9\.\s+COMPARAÇÃO COM AS CARTAS', None)
d3794_text = d3794_part1 + "\n\n" + d3794_part2

print(f"D3790 (hook): {len(d3790_text)} chars")
print(f"D3791 (carousel): {len(d3791_text)} chars")
print(f"D3792 (ad): {len(d3792_text)} chars")
print(f"D3793 (letter): {len(d3793_text)} chars")
print(f"D3794 (script): {len(d3794_text)} chars")

total_slices = len(d3790_text) + len(d3791_text) + len(d3792_text) + len(d3793_text) + len(d3794_text)
print(f"Total sliced chars: {total_slices} vs M3 chars: {len(m3_text)}")
