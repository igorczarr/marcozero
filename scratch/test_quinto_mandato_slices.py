import re

with open('scratch/quinto_mandato_raw.txt', 'r', encoding='utf-8') as f:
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

d3795_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3795_text = m3_intro + "\n\n" + d3795_body if m3_intro else d3795_body

d3796_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')
d3792_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3798_text = get_m3_section_range(r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+COMPARAÇÃO DAS QUATRO')

d3799_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3799_part2 = get_m3_section_range(r'^9\.\s+COMPARAÇÃO DAS QUATRO', None)
d3799_text = d3799_part1 + "\n\n" + d3799_part2

print(f"D3795 (hook): {len(d3795_text)} chars")
print(f"D3796 (carousel): {len(d3796_text)} chars")
print(f"D3797 (ad): {len(d3792_text)} chars")
print(f"D3798 (letter): {len(d3798_text)} chars")
print(f"D3799 (script): {len(d3799_text)} chars")

total_slices = len(d3795_text) + len(d3796_text) + len(d3792_text) + len(d3798_text) + len(d3799_text)
print(f"Total sliced chars: {total_slices} vs M3 chars: {len(m3_text)}")
