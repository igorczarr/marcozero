import os
from dotenv import load_dotenv
load_dotenv()

from modules.radar.feeds import build_profile, tokens_of, _norm
import requests
import re
from datetime import datetime, timezone, timedelta

NOISE_TERMS = {
    "futebol", "escalacao", "escalacoes", "palmeiras", "vasco", "flamengo", "corinthians",
    "sao paulo", "santos", "gremio", "internacional", "cruzeiro", "atletico", "botafogo",
    "brighton", "manchester", "chelsea", "arsenal", "liverpool", "barcelona", "real madrid",
    "futsal", "campeonato", "rodada", "tabela", "gol", "gols", "jogo", "jogos", "placar",
    "novela", "bbb", "reality", "fofoca", "atriz", "ator", "celebridade", "cantor", "cantora",
    "show", "ingresso", "ingressos", "loterias", "mega-sena", "resultado do jogo", "copa",
    "horoscopo", "signo", "governo federal", "inss", "assinatura gov", "beneficio", "clube",
    "eva mendes", "lutador", "ufc", "lutadores"
}

def is_noise(text: str) -> bool:
    norm = _norm(text)
    for term in NOISE_TERMS:
        if re.search(r'\b' + re.escape(term) + r'\b', norm):
            return True
    return False

profile = build_profile("Marketing", "marketing digital, branding, posicionamento, vendas no instagram")
print("Tokens do nicho:", profile["tokens"])

# Teste com ruídos
tests = [
    "assinatura gov",
    "city x brighton",
    "ingresso palmeiras x vasco",
    "futsal",
    "eva mendes",
    "5 erros de marketing digital que destroem suas vendas",
    "novo algoritmo do instagram 2026",
]
print("\nTeste de ruído:")
for t in tests:
    print(f"'{t}' -> is_noise={is_noise(t)}")
