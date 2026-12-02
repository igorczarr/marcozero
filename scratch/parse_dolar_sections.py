import re

with open(r'scratch\dolar_agora_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean tags
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text).strip()

m1_start = text.find("PARTE 1 — A OPORTUNIDADE DE COMPRA DO DÓLAR")
m2_start = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
concl_start = text.find("Carta 16 concluída")

print(f"M1 index: {m1_start}, M2 index: {m2_start}, M3 index: {m3_start}, Concl index: {concl_start}")

m1_content = text[m1_start:m2_start].strip()
m2_content = text[m2_start:m3_start].strip()
m3_content = text[m3_start:].strip()

print(f"M1 length: {len(m1_content)} chars")
print(f"M2 length: {len(m2_content)} chars")
print(f"M3 length: {len(m3_content)} chars")

# Check M3 section headers
m3_headers = re.findall(r'(\d+\.\s+[^\n]+)', m3_content)
print(f"\nM3 Headers count: {len(m3_headers)}")
for h in m3_headers:
    print("  ", h[:70])
