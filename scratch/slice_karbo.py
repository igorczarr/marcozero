with open('scratch/joe_karbo_raw.txt', 'r', encoding='utf-8') as f:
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
s22_idx = text.find('22. Cinco variações de gancho — desenvolvimento completo')
s23_idx = text.find('23. Linhas argumentativas — da provocação à decisão')
s24_idx = text.find('24. Linha editorial — transformar a carta em um sistema contínuo de conteúdo')
s25_idx = text.find('25. Arquitetura de oferta — da promessa à resposta')
s27_idx = text.find('27. Template completo de anúncio — versão longa')
s28_idx = text.find('28. Template de anúncio — versões por canal')
s29_idx = text.find('29. Template de carrossel — 12 slides')
s30_idx = text.find('30. Exemplo aplicado a um estúdio de branding')
s31_idx = text.find('31. Outras adaptações por modelo de negócio')

print('Ganchos (s22 to s23):', len(text[s22_idx:s23_idx]))
print('Linhas argumentativas (s23 to s24):', len(text[s23_idx:s24_idx]))
print('Linha editorial (s24 to s25):', len(text[s24_idx:s25_idx]))
print('Oferta e Risco (s25 to s27):', len(text[s25_idx:s27_idx]))
print('Anúncio template longo + canais (s27 to s29):', len(text[s27_idx:s29_idx]))
print('Carrossel template (s29 to s30):', len(text[s29_idx:s30_idx]))
print('Exemplo branding (s30 to s31):', len(text[s30_idx:s31_idx]))
