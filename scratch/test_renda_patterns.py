import re

with open(r'scratch\renda_automatica_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+Big Idea e linhas argumentativas extraídas',
    r'2\.\s+Cinco variações de gancho',
    r'3\.\s+Template de anúncio',
    r'4\.\s+Template de carrossel',
    r'5\.\s+Direção visual para anúncio e carrossel',
    r'6\.\s+Linha editorial — oito pilares',
    r'7\.\s+Calendário editorial',
    r'8\.\s+Arquitetura de oferta extraída',
    r'9\.\s+Template de oferta',
    r'10\.\s+Mecanismo de garantia',
    r'11\.\s+Checklist de adaptação para clientes',
    r'12\.\s+Comparação com as cartas anteriores',
    r'13\.\s+Ficha de referência da biblioteca',
    r'Conclusão geral'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
