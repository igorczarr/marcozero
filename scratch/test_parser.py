import re
import json

with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean user request tags if present
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text)
text = text.strip()

# Find boundary markers
m1_start = text.find("PARTE 1 — O CONVITE E A TRANSFORMAÇÃO DO INVESTIDOR")
m2_start = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

print(f"M1 index: {m1_start}, M2 index: {m2_start}, M3 index: {m3_start}")

m1_content = text[m1_start:m2_start].strip()
m2_content = text[m2_start:m3_start].strip()
m3_content = text[m3_start:].strip()

print(f"M1 length: {len(m1_content)} chars")
print(f"M2 length: {len(m2_content)} chars")
print(f"M3 length: {len(m3_content)} chars")

# Now let's slice M3 for derivatives
# Let's see the section headers in M3
m3_section_patterns = [
    r'1\.\s+EXTRAÇÃO DA BIG IDEA',
    r'2\.\s+CINCO VARIAÇÕES DE GANCHO',
    r'3\.\s+TEMPLATE DE ANÚNCIO',
    r'4\.\s+TEMPLATE DE CARROSSEL',
    r'5\.\s+EXTRAÇÃO DAS LINHAS ARGUMENTATIVAS',
    r'6\.\s+COMO TRANSFORMAR A LINHA EDITORIAL',
    r'7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA',
    r'8\.\s+APLICAÇÃO DO MECANISMO',
    r'9\.\s+TEMPLATE DE CONSTRUÇÃO DA OFERTA',
    r'10\.\s+EXTRAÇÃO DO MECANISMO DE GARANTIA',
    r'11\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES',
    r'12\.\s+FICHA DE REFERÊNCIA',
    r'Carta 15 concluída'
]

matches = []
for p in m3_section_patterns:
    m = re.search(p, m3_content)
    if m:
        matches.append((p, m.start()))
    else:
        print(f"Pattern not found in M3: {p}")

for p, pos in matches:
    print(f"M3 pattern '{p}' at pos {pos}")
