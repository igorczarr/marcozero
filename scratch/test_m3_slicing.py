import re

with open('scratch/cold_sweat_raw.txt', 'r', encoding='utf-8') as f:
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

d3780_text = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3781_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')
d3782_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3783_text = get_m3_section_range(r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^10\.\s+A ARQUITETURA COMPLETA')

d3784_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3784_part2 = get_m3_section_range(r'^10\.\s+A ARQUITETURA COMPLETA', None)
d3784_text = d3784_part1 + "\n\n" + d3784_part2

print(f"D3780 (hook): {len(d3780_text)} chars")
print(f"D3781 (carousel): {len(d3781_text)} chars")
print(f"D3782 (ad): {len(d3782_text)} chars")
print(f"D3783 (letter): {len(d3783_text)} chars")
print(f"D3784 (script): {len(d3784_text)} chars")

total_slices = len(d3780_text) + len(d3781_text) + len(d3782_text) + len(d3783_text) + len(d3784_text)
print(f"Total sliced chars: {total_slices} vs M3 chars: {len(m3_text)}")
