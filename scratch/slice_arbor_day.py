with open('scratch/arbor_day_raw.txt', 'r', encoding='utf-8') as f:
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
s20_idx = text.find('20. Cinco variações de gancho')
s21_idx = text.find('21. Linhas argumentativas — como sustentar a oferta')
s22_idx = text.find('22. Linha editorial — sete pilares')
s23_idx = text.find('23. Mecanismo de oferta — decomposição do pacote original')
s26_idx = text.find('26. Exemplo de aplicação — estúdio de branding')
s27_idx = text.find('27. Template completo de anúncio — estrutura Arbor Day')
s28_idx = text.find('28. Template completo de carrossel — 10 slides')
s29_idx = text.find('29. Checklist de implementação antes de publicar')

print('Ganchos (s20 to s21):', len(text[s20_idx:s21_idx]))
print('Linha editorial (s22 to s23):', len(text[s22_idx:s23_idx]))
print('Oferta e Risco (s23 to s26):', len(text[s23_idx:s26_idx]))
print('Exemplo aplicado branding (s26 to s27):', len(text[s26_idx:s27_idx]))
print('Anúncio template (s27 to s28):', len(text[s27_idx:s28_idx]))
print('Carrossel template (s28 to s29):', len(text[s28_idx:s29_idx]))
