import re

with open('scratch/cafezinho_raw.txt', 'r', encoding='utf-8') as f:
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

d3785_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3785_text = m3_intro + "\n\n" + d3785_body if m3_intro else d3785_body

d3786_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')
d3787_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3788_text = get_m3_section_range(r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+DEBRIEFING FINAL')

d3789_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3789_part2 = get_m3_section_range(r'^9\.\s+DEBRIEFING FINAL', None)
d3789_text = d3789_part1 + "\n\n" + d3789_part2

print(f"D3785 (hook): {len(d3785_text)} chars")
print(f"D3786 (carousel): {len(d3786_text)} chars")
print(f"D3787 (ad): {len(d3787_text)} chars")
print(f"D3788 (letter): {len(d3788_text)} chars")
print(f"D3789 (script): {len(d3789_text)} chars")

total_slices = len(d3785_text) + len(d3786_text) + len(d3787_text) + len(d3788_text) + len(d3789_text)
print(f"Total sliced chars: {total_slices} vs M3 chars: {len(m3_text)}")
