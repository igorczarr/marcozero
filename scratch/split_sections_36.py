with open('scratch/carta_36_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1\nTranscrição integral da carta')
m2_idx = text.find('MÓDULO 2\nDebriefing estratégico e análise crítica')
m3_idx = text.find('MÓDULO 3\nDesdobramentos práticos e modelos reutilizáveis')

print(f"M1 index: {m1_idx}")
print(f"M2 index: {m2_idx}")
print(f"M3 index: {m3_idx}")

header = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:].strip()

print(f"Header length: {len(header)}")
print(f"M1 length: {len(m1_text)}")
print(f"M2 length: {len(m2_text)}")
print(f"M3 length: {len(m3_text)}")
