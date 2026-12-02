import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

standardized_map = {
    "db-3408": {"id_num": 3408, "letter": 1, "carta": 43, "title": "Carta 43 — The Wall Street Journal (Letter #1): O Conto dos Dois Homens"},
    "db-3431": {"id_num": 3431, "letter": 6, "carta": 44, "title": "Carta 44 — Bottom Line Personal (Letter #6): O Que Médicos e Advogados Fazem"},
    "db-3436": {"id_num": 3436, "letter": 7, "carta": None, "title": "The Economist (Letter #7): O Segredo de Quem Toma Decisões no Mundo"},
    "db-3406": {"id_num": 3406, "letter": 2, "carta": None, "title": "Newsweek (Letter #2): A Verdade Inconveniente que a Mídia Esconde"},
    "db-3438": {"id_num": 3438, "letter": 10, "carta": None, "title": "The Rogue Trader (Letter #10): Lucro com os Insiders sem Infringir uma Lei"},
    "db-3404": {"id_num": 3404, "letter": 4, "carta": None, "title": "Fly Fisherman (Letter #4): Aqui se Fala a Língua das Trutas"},
    "db-3437": {"id_num": 3437, "letter": 15, "carta": None, "title": "The Ken Roberts Company (Letter #15): A Técnica Incrível para o Sucesso"},
    "db-3405": {"id_num": 3405, "letter": 5, "carta": None, "title": "International Living (Letter #5): Um Mundo de Oportunidades"},
    "db-3434": {"id_num": 3434, "letter": 12, "carta": None, "title": "Popular Mechanics (Letter #12): A Enciclopédia Faça-Você-Mesmo"},
    "db-3439": {"id_num": 3439, "letter": 11, "carta": None, "title": "Wall Street Underground (Letter #11): Os Segredos Proibidos de Wall Street"},
    "db-3432": {"id_num": 3432, "letter": 13, "carta": None, "title": "Childcraft (Letter #13): Uma Viagem pelo Espaço (Curiosidade e Aprendizado)"},
    "db-3435": {"id_num": 3435, "letter": 16, "carta": None, "title": "Swiss Money Strategies (Letter #16): Estratégias Financeiras Suíças para Proteger seu Patrimônio"},
    "db-3433": {"id_num": 3433, "letter": 14, "carta": None, "title": "Gene Schwartz (Letter #14): Queime as Doenças do Seu Corpo com a Palma da Mão"},
    "db-3409": {"id_num": 3409, "letter": 17, "carta": None, "title": "American Express (Letter #17): O Cartão Não É Para Todos — O Convite de US$ 1 Bilhão"},
    "db-3407": {"id_num": 3407, "letter": 3, "carta": None, "title": "Prevention (Letter #3): A Sabedoria da Avó e o Segredo da Saúde Natural"},
    "db-3412": {"id_num": 3412, "letter": 29, "carta": None, "title": "Thompson Cigar (Letter #29): 15 Rios para Atravessar e Apenas 7 Pontes"},
    "db-3410": {"id_num": 3410, "letter": 27, "carta": None, "title": "Admiral Byrd (Letter #27): Expedição Transpolar — Uma Missão Histórica"},
    "db-3411": {"id_num": 3411, "letter": 28, "carta": None, "title": "Omaha Steaks (Letter #28): O Convite Particular para Cortes Nobres de Restaurante"},
    "db-3416": {"id_num": 3416, "letter": 34, "carta": None, "title": "The Nature Conservancy (Letter #34): O Pássaro Irritado e a Compra de Terras"},
    "db-3414": {"id_num": 3414, "letter": 31, "carta": None, "title": "US Historical Society (Letter #31): Prato de Vitral Iwo Jima — Memória e Legado"},
    "db-3413": {"id_num": 3413, "letter": 30, "carta": None, "title": "Red Cooper (Letter #30): A Grapefruit do Século XXI (Orange-Sweet)"},
    "db-3418": {"id_num": 3418, "letter": 36, "carta": None, "title": "Sherwin Cody School of English (Letter #36): Você Comete Estes Erros em Inglês?"},
    "db-3415": {"id_num": 3415, "letter": 33, "carta": None, "title": "The National Arbor Day Foundation (Letter #33): Dez Árvores Gratuitas e a Missão Trees for America"},
    "db-3421": {"id_num": 3421, "letter": 39, "carta": None, "title": "Joe Karbo (Letter #39): The Lazy Man's Way to Riches — O Caminho do Homem Preguiçoso para a Riqueza"},
    "db-3420": {"id_num": 3420, "letter": 38, "carta": None, "title": "U.S. School of Music (Letter #38): Eles Riram Quando Me Sentei ao Piano (John Caples)"},
    "db-3419": {"id_num": 3419, "letter": 37, "carta": None, "title": "Verbal Advantage (Letter #37): Deixe-me Revelar os Segredos de Uma Conversa Sem Medo"},
    "db-3424": {"id_num": 3424, "letter": 42, "carta": None, "title": "Biohio Research (Letter #42): Dentistas e Médicos Gananciosos Estão Furiosos!"},
    "db-3423": {"id_num": 3423, "letter": 41, "carta": None, "title": "American Freecare Systems (Letter #41): Como Conseguir Assistência Médica Gratuita na América!"},
    "db-3422": {"id_num": 3422, "letter": 40, "carta": None, "title": "Dale Carnegie (Letter #40): Como Conquistar Amigos e Influenciar Pessoas"},
    "db-3427": {"id_num": 3427, "letter": 46, "carta": None, "title": "Health Sciences Institute (Letter #46): 11 Avanços e Ameaças Médicas que Vão Abalar o Mundo"},
    "db-3426": {"id_num": 3426, "letter": 45, "carta": None, "title": "Phillips Publishing (Letter #45): Medically-Proven Miracles of Healing (Julian Whitaker)"},
    "db-3425": {"id_num": 3425, "letter": 43, "carta": None, "title": "Rolls-Royce (Letter #43): O Anúncio de David Ogilvy (At 60 Miles an Hour...)"},
    "db-3429": {"id_num": 3429, "letter": 49, "carta": None, "title": "Bob Bly / PDR (Letter #49): Physicians' Desk Reference Snap Pack"},
    "db-3428": {"id_num": 3428, "letter": 48, "carta": None, "title": "The Oxford Club (Letter #48): A Man's Right to Wealth — O Direito de um Homem à Riqueza"},
    "db-3430": {"id_num": 3430, "letter": 50, "carta": None, "title": "Jay Abraham (Letter #50): Name Your Own Price — Dutch Auction de US$ 2,3 Milhões"},
    "db-3524": {"id_num": 3524, "letter": None, "carta": None, "title": "Empiricus: Revelada Minha Carteira Pessoal — 10 Anos Superando o CDI (Caio Mesquita)"},
    "db-3522": {"id_num": 3522, "letter": None, "carta": None, "title": "Empiricus: Open House — Tenha a Empiricus à sua Disposição por 48 Horas (Felipe Miranda)"},
    "db-3521": {"id_num": 3521, "letter": None, "carta": None, "title": "James Altucher: Reinvent Yourself — Uma Cópia Reservada em Seu Nome"},
    "db-3526": {"id_num": 3526, "letter": None, "carta": None, "title": "Port Phillip Publishing: Your Exclusive Invitation — The Alliance (Simon Munton & Vern Gowdie)"},
    "db-3523": {"id_num": 3523, "letter": None, "carta": None, "title": "Money Morning: Become One of 250 Partners in a Venture Capital Firm (Michael Robinson)"},
    "db-3520": {"id_num": 3520, "letter": None, "carta": None, "title": "The Oxford Club: A Private Placement in an Exclusive Pre-IPO Opportunity (Julia Guth & Andrew Gordon)"},
    "db-3525": {"id_num": 3525, "letter": None, "carta": None, "title": "Agora Inc.: There's a Cold Sweat on the Back of Your Neck — The Great American Credit Collapse (Bill Bonner)"},
    "db-3493": {"id_num": 3493, "letter": None, "carta": None, "title": "Empiricus: Os Melhores Fundos de Investimento — Cafezinho (Luciana Seabra)"},
    "db-3528": {"id_num": 3528, "letter": None, "carta": None, "title": "Empiricus: O Novo Futuro do Seu Dinheiro — 10 Anos de Tranquilidade (Luciana Seabra)"},
    "db-3495": {"id_num": 3495, "letter": 37, "carta": 37, "title": "Carta 37 — Empiricus: O Quinto Mandato Lula — Palavra do Estrategista (Felipe Miranda)"},
    "db-3527": {"id_num": 3527, "letter": None, "carta": None, "title": "Empiricus: Sociedade dos Investidores — Convite Faça Parte do Meu Grupo Privado"},
    "db-3491": {"id_num": 3491, "letter": None, "carta": None, "title": "Empiricus: A Hora de Comprar Dólar é AGORA — Os Melhores Fundos de Investimento (Luciana Seabra)"},
    "db-3529": {"id_num": 3529, "letter": 17, "carta": 17, "title": "Carta 17 — Empiricus: A Estratégia da Renda Automática (Double Income — Felipe Miranda)"},
    "db-3542": {"id_num": 3542, "letter": 18, "carta": 18, "title": "Carta 18 — Empiricus: Vacas Leiteiras — Renda Recorrente com Dividendos"},
    "db-3540": {"id_num": 3540, "letter": 19, "carta": 19, "title": "Carta 19 — Empiricus: Projeto 1MR — 1 Milhão de Reais Rápido na Sua Conta"},
    "db-3531": {"id_num": 3531, "letter": 20, "carta": 20, "title": "Carta 20 — Empiricus: Como Dar um Passo Definitivo para Garantir Seu Futuro Financeiro"},
    "db-3532": {"id_num": 3532, "letter": 21, "carta": 21, "title": "Carta 21 — Empiricus: Consultoria Personalizada — Restam Apenas 11 Inscrições (Walter Poladian)"},
    "db-3534": {"id_num": 3534, "letter": 22, "carta": 22, "title": "Carta 22 — Empiricus: Essa Tática Simples Vai Contra Tudo Que Estão Fazendo no Mercado! (Serious Trader — Sérgio Oba)"},
    "db-3530": {"id_num": 3530, "letter": 23, "carta": 23, "title": "Carta 23 — Empiricus: O Cheque — A Aposta de Felipe Miranda na Carteira Empiricus"},
    "db-3533": {"id_num": 3533, "letter": 24, "carta": 24, "title": "Carta 24 — Empiricus: Contrarian Trader — 5 Anos de Rentabilidade em Uma Operação (Sérgio Oba)"},
    "db-3539": {"id_num": 3539, "letter": 25, "carta": 25, "title": "Carta 25 — Empiricus: O Código Secreto Para a Multiplicação de Capital (Microcap Alert)"},
    "db-3535": {"id_num": 3535, "letter": 26, "carta": 26, "title": "Carta 26 — Empiricus: Estratégia Para Ganhar no Curto Prazo (Long & Short — Max Bohm)"},
    "db-3538": {"id_num": 3538, "letter": 27, "carta": 27, "title": "Carta 27 — Empiricus: M5M PRO (Retorno Garantido) — Uma Estratégia Para Lucrar em 12 Meses"},
    "db-3541": {"id_num": 3541, "letter": 28, "carta": 28, "title": "Carta 28 — Empiricus: Seu Patrimônio de Uma Vida Merece Uma Consultoria Pessoal (Walter Poladian)"},
    "db-3536": {"id_num": 3536, "letter": 29, "carta": 29, "title": "Carta 29 — Empiricus: Você Já Viu Um Investimento em Imóveis Desta Maneira? (FIIs Degustação)"},
    "db-3537": {"id_num": 3537, "letter": 30, "carta": 30, "title": "Carta 30 — Empiricus: Flash Trader System® — De R$ 500 para R$ 43.853,08 (Rodolfo Amstalden)"},
    "db-3546": {"id_num": 3546, "letter": 31, "carta": 31, "title": "Carta 31 — Money Map Press: Desperate for a New Drug (Passport Club & Tinnitus Biotech — Mike Ward)"},
    "db-3545": {"id_num": 3545, "letter": 32, "carta": 32, "title": "Carta 32 — Crisis Education: The 4-Foot Farm Blueprint — Independência Alimentar em 4x4 Pés"},
    "db-3548": {"id_num": 3548, "letter": 34, "carta": 34, "title": "Carta 34 — Empiricus: Não Pague a Próxima Parcela do Seu Financiamento (T.C.R.A.)"},
    "db-3544": {"id_num": 3544, "letter": 35, "carta": 35, "title": "Carta 35 — Empiricus: A Tríade da Renda — Felipe Miranda (Série Double Income®)"},
    "db-3550": {"id_num": 3550, "letter": 36, "carta": 36, "title": "Carta 36 — Empiricus: Os Melhores Investimentos para Quem Não Quer Sair do Itaú (Beatriz Cutait)"},
    "db-3549": {"id_num": 3549, "letter": 38, "carta": 38, "title": "Carta 38 — Empiricus: O Calendário “Mágico” da Renda Extra — Luiz Rogé (Série High Yield)"},
    "db-3547": {"id_num": 3547, "letter": 39, "carta": 39, "title": "Carta 39 — Empiricus: Fique Milionário Pagando Aluguel — Método da Multiplicação Imobiliária"},
    "db-3490": {"id_num": 3490, "letter": 40, "carta": 40, "title": "Carta 40 — Empiricus: Veja Como Investir SEM DINHEIRO — Long & Short (Max Bohm)"},
    "db-3484": {"id_num": 3484, "letter": 41, "carta": 41, "title": "Carta 41 — Empiricus: O Código Secreto da Multiplicação de Capital — Empiricus Insider"},
    "db-3556": {"id_num": 3556, "letter": 42, "carta": 42, "title": "Carta 42 — Empiricus: Os Cinco Segredos Financeiros Mais Valiosos de 2017 (Felipe Miranda)"}
}

conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("Updating Neon DB library_items with standardized titles and letter numbers...")
for cid, info in standardized_map.items():
    item_id = info["id_num"]
    new_title = info["title"]
    letter_num = info["letter"]
    carta_num = info["carta"]
    
    cur.execute("SELECT metadata_json FROM library_items WHERE id = %s;", (item_id,))
    res = cur.fetchone()
    meta = {}
    if res and res[0]:
        if isinstance(res[0], dict):
            meta = res[0]
        elif isinstance(res[0], str):
            try:
                meta = json.loads(res[0])
            except Exception:
                meta = {}
    
    meta["letter_number"] = letter_num
    meta["carta_number"] = carta_num
    
    cur.execute("""
        UPDATE library_items
        SET title = %s,
            metadata_json = %s,
            updated_at = NOW()
        WHERE id = %s;
    """, (
        new_title,
        json.dumps(meta),
        item_id
    ))

conn.commit()
cur.close()
conn.close()
print("Neon DB library_items updated successfully!")

# 2. Update output/swipefile_catalog.json and frontend/public/data/swipefile_catalog.json
for cat_path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    if not os.path.exists(cat_path):
        continue
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    for item in catalog:
        cid = item.get('id')
        if cid in standardized_map:
            info = standardized_map[cid]
            item['title'] = info['title']
            item['letter_number'] = info['letter']
            item['carta_number'] = info['carta']
            if 'meta' in item and isinstance(item['meta'], dict):
                item['meta']['letter_number'] = info['letter']
                item['meta']['carta_number'] = info['carta']
    
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    print(f"Updated {cat_path} successfully ({len(catalog)} items)!")

print("\nAll swipe file titles standardized across DB and JSON catalogs!")
