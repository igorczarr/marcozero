import re

with open(r'scratch\passo_definitivo_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+BIG IDEA APLICÁVEL',
    r'2\.\s+CINCO VARIAÇÕES DE GANCHO',
    r'3\.\s+TEMPLATE DE ANÚNCIO',
    r'4\.\s+TEMPLATE DE CARROSSEL',
    r'5\.\s+LINHA EDITORIAL — OITO PILARES',
    r'6\.\s+ARQUITETURA DE OFERTA',
    r'7\.\s+TEMPLATE DE OFERTA BUNDLED',
    r'8\.\s+TEMPLATE DE GARANTIA DE EXPERIMENTAÇÃO',
    r'9\.\s+PONTOS DE CONTROLE ANTES DE PUBLICAR UMA ADAPTAÇÃO',
    r'10\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES',
    r'11\.\s+FICHA DE REFERÊNCIA',
    r'CONCLUSÃO — O QUE A CARTA 20 ACRESCENTA À BIBLIOTECA'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
