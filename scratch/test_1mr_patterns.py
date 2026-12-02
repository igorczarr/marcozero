import re

with open(r'scratch\projeto_1mr_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+Big Idea extraída e ângulos argumentativos',
    r'2\.\s+Cinco variações de gancho',
    r'3\.\s+Template de anúncio',
    r'4\.\s+Template de carrossel',
    r'5\.\s+Linha editorial — oito pilares',
    r'6\.\s+Mecanismo de oferta',
    r'7\.\s+Template de oferta',
    r'8\.\s+Mecanismo de garantia',
    r'9\.\s+Storytelling final',
    r'10\.\s+Comparação com as cartas anteriores',
    r'11\.\s+Checklist de adaptação responsável',
    r'12\.\s+Ficha de referência',
    r'Conclusão — o que a Carta 19 acrescenta à biblioteca'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
