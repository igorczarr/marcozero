import re

with open(r'scratch\consultoria_personalizada_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")
m3_content = text[m3_start:].strip()

patterns = [
    r'1\.\s+BIG IDEA PARA APLICAÇÃO EM OUTROS MERCADOS',
    r'2\.\s+CINCO VARIAÇÕES DE GANCHO',
    r'3\.\s+TEMPLATE DE ANÚNCIO',
    r'4\.\s+TEMPLATE DE CARROSSEL',
    r'5\.\s+DIREÇÃO VISUAL PARA O CARROSSEL',
    r'6\.\s+LINHA EDITORIAL — O TERRITÓRIO DO DIAGNÓSTICO E DA DECISÃO',
    r'7\.\s+CALENDÁRIO EDITORIAL SUGERIDO',
    r'8\.\s+MECANISMO DE OFERTA — A CONSULTORIA COMO PRODUTO PREMIUM',
    r'9\.\s+EXEMPLO DE APLICAÇÃO — DIAGNÓSTICO ESTRATÉGICO DE MARCA',
    r'10\.\s+TEMPLATE COMPLETO DE OFERTA',
    r'11\.\s+MECANISMO DE GARANTIA — SATISFAÇÃO, NÃO RENTABILIDADE',
    r'12\.\s+ESCASSEZ OPERACIONAL — LIMITAR PELA CAPACIDADE REAL',
    r'13\.\s+POSICIONAMENTO — O ESPECIALISTA QUE OUVE ANTES DE RECOMENDAR',
    r'14\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES',
    r'15\.\s+FICHA DE REFERÊNCIA',
    r'16\.\s+CONCLUSÃO — O QUE A CARTA 21 ENSINA'
]

for p in patterns:
    m = re.search(p, m3_content)
    if m:
        print(f"Pattern '{p}': pos {m.start()}")
    else:
        print(f"Pattern NOT found: '{p}'")
