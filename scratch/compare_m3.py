with open('scratch/verbal_advantage_raw.txt', 'r', encoding='utf-8') as f:
    raw = f.read()

# Let's check some key phrases from user's message
phrases = [
    "A fonte desta análise é o anúncio de página inteira reproduzido na página 258",
    "A AWAI organiza o anúncio por meio de cinco movimentos",
    "19. A arquitetura central: desejo, imagem, promessa, prova e impulso final",
    "48. Síntese operacional: como usar a carta em um projeto real",
    "49. Referência e limites documentais",
    "O Módulo 3 agora contém 31 seções de estudo e implementação"
]

for p in phrases:
    print(f"'{p[:40]}...': found={p in raw or p.lower() in raw.lower()}")
