import re

with open(r'scratch\vacas_leiteiras_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+Big Idea aplicada',
    r'2\.\s+Cinco variações de gancho',
    r'3\.\s+Template de anúncio',
    r'4\.\s+Template de carrossel',
    r'5\.\s+Linha editorial — oito pilares',
    r'6\.\s+Arquitetura de oferta',
    r'7\.\s+Template de oferta reutilizável',
    r'8\.\s+Mecanismo de garantia',
    r'9\.\s+Aplicação em outros segmentos',
    r'10\.\s+Checklist para adaptar a estrutura a um cliente',
    r'11\.\s+Comparação com cartas anteriores',
    r'12\.\s+Ficha de referência da biblioteca',
    r'Conclusão geral'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
