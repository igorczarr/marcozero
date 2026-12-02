with open('scratch/verbal_advantage_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 - TRANSCRIÇÃO TRADUZIDA')
m2_idx = text.find('MÓDULO 2 - DEBRIEFING E ESTUDO ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 - EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA COMPLETA')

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
s28_idx = text.find('28. Cinco variações de gancho - desenvolvimento completo')
s29_idx = text.find('29. Dez linhas argumentativas - desenvolvimento e prova necessária')
s30_idx = text.find('30. Linha editorial - sete pilares plenamente desenvolvidos')
s32_idx = text.find('32. Arquitetura da oferta original e sua interpretação correta')
s35_idx = text.find('35. Template de anúncio longo - carta de vendas adaptável')
s36_idx = text.find('36. Anúncio curto para redes sociais')
s37_idx = text.find('37. Roteiro de anúncio em vídeo')
s38_idx = text.find('38. Template de carrossel com 12 páginas')
s39_idx = text.find('39. Exemplo preenchido para um estúdio de branding')
s40_idx = text.find('40. Exemplo preenchido para uma consultoria de comunicação profissional')
s41_idx = text.find('41. Matriz de objeções e respostas')

print('Ganchos (s28 to s29):', len(text[s28_idx:s29_idx]))
print('Linhas argumentativas (s29 to s30):', len(text[s29_idx:s30_idx]))
print('Linha editorial (s30 to s32):', len(text[s30_idx:s32_idx]))
print('Oferta e Garantia (s32 to s35):', len(text[s32_idx:s35_idx]))
print('Anúncio templates (s35 to s38):', len(text[s35_idx:s38_idx]))
print('Carrossel template (s38 to s39):', len(text[s38_idx:s39_idx]))
print('Exemplo branding (s39 to s40):', len(text[s39_idx:s40_idx]))
print('Exemplo consultoria (s40 to s41):', len(text[s40_idx:s41_idx]))
