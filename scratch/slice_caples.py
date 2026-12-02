with open('scratch/us_school_music_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO TRADUZIDA')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING E ESTUDO ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA')

print('m1_idx:', m1_idx)
print('m2_idx:', m2_idx)
print('m3_idx:', m3_idx)

body_text = text[:m2_idx].strip()
study_text = text[m2_idx:m3_idx].strip()
practical_text = text[m3_idx:].strip()

print(f'Body text length: {len(body_text)} chars')
print(f'Study text length: {len(study_text)} chars')
print(f'Practical text length: {len(practical_text)} chars')

# Derivative sections
s32_idx = text.find('3.2. Cinco variações de gancho')
s33_idx = text.find('3.3. Nove linhas argumentativas')
s34_idx = text.find('3.4. Linha editorial: sete pilares')
s36_idx = text.find('3.6. Mecanismo de oferta original')
s38_idx = text.find('3.8. Template completo de anúncio — estrutura John Caples')
s39_idx = text.find('3.9. Templates por canal')
s310_idx = text.find('3.10. Template de carrossel — 12 slides')
s311_idx = text.find('3.11. Exemplo completo de aplicação — estúdio de branding')
s312_idx = text.find('3.12. Adaptação para diferentes segmentos')

print('Ganchos (s32 to s33):', len(text[s32_idx:s33_idx]))
print('Linhas argumentativas (s33 to s34):', len(text[s33_idx:s34_idx]))
print('Linha editorial (s34 to s36):', len(text[s34_idx:s36_idx]))
print('Oferta e Garantia (s36 to s38):', len(text[s36_idx:s38_idx]))
print('Anúncio templates (s38 to s310):', len(text[s38_idx:s310_idx]))
print('Carrossel template (s310 to s311):', len(text[s310_idx:s311_idx]))
print('Exemplo branding (s311 to s312):', len(text[s311_idx:s312_idx]))
