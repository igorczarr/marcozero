import re

with open(r'scratch\dolar_agora_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+EXTRAÇÃO DA BIG IDEA',
    r'2\.\s+CINCO VARIAÇÕES DE GANCHO',
    r'3\.\s+TEMPLATE DE ANÚNCIO',
    r'4\.\s+TEMPLATE DE CARROSSEL',
    r'5\.\s+EXTRAÇÃO DAS LINHAS ARGUMENTATIVAS',
    r'6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA',
    r'7\.\s+TEMPLATE DE OFERTA',
    r'8\.\s+EXTRAÇÃO DO MECANISMO DE GARANTIA',
    r'9\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES',
    r'10\.\s+FICHA DE REFERÊNCIA',
    r'CONCLUSÃO — O QUE REALMENTE DEVEMOS EXTRAIR DA CARTA\?'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
