"""
Modulo de Curadoria de Elite e Enxugamento do Acervo.
Implementa o padrao de Copywriter Senior Orion:
- 159 Cartas Mestres mantidas integralmente no Swipe File.
- 20 Ganchos Autorais de Elite (sem cliches de IA, com lexico refinado).
- 20 Roteiros de Reels/Shorts Prontos para Gravacao (dialogos naturais, direcao de cena real).
- 20 Carrosseis Editoriais de Alta Retencao (ensaios visuais em 8 laminas).
- 20 Anuncios de Resposta Direta Reais (angulos confessionais, jornalisticos e de estudo de caso).
- Taxonomia completa de Mecanismo Unico e Big Idea para filtragem inteligente.
"""
import os
import sys
import json
import psycopg2
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CATALOG_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
FRONTEND_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")

from modules.swipefile.curated_elite_data import ELITE_MASTERPIECES

# Tipos Canonicos de Mecanismo Unico
MECHANISM_TYPES = [
    "Todos os Mecanismos",
    "Bifurcação de Destinos",
    "Quebra de Causa Raiz",
    "Contraste de Assimetria",
    "Inimigo Oculto",
    "Alavanca de Eficiência",
    "Prova Irrefutável",
    "Alerta de Inflexão",
    "Desmistificação Tática"
]

# Tipos Canonicos de Big Idea
BIG_IDEA_TYPES = [
    "Todas as Big Ideas",
    "Contrarian (Oposto do Óbvio)",
    "Revelação de Bastidores",
    "Oportunidade Oculta",
    "Alerta de Risco Iminente",
    "Transformação em 1ª Pessoa",
    "Comparativo Injusto"
]

def load_master_letters():
    """Carrega as 159 cartas mestres originais desduplicadas."""
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        all_items = json.load(f)

    letters = [
        it for it in all_items
        if it.get("item_type") == "letter" or it.get("category") not in ["Ganchos", "Roteiros", "Carrosséis", "Anúncios"]
    ]

    for let in letters:
        title = let.get("title", "").lower()
        sub = (let.get("source_category") or let.get("category") or "").lower()

        if "wall street journal" in title or "dois homens" in title:
            let["unique_mechanism_type"] = "Bifurcação de Destinos"
            let["big_idea_type"] = "Contrarian (Oposto do Óbvio)"
        elif "saúde" in title or "saúde" in sub or "próstata" in title or "ômega" in title or "toxinas" in title or "diabetes" in title:
            let["unique_mechanism_type"] = "Quebra de Causa Raiz"
            let["big_idea_type"] = "Contrarian (Oposto do Óbvio)"
        elif "medo" in sub or "queda" in title or "recessão" in title or "poupança" in title or "alerta" in title or "fim do brasil" in title:
            let["unique_mechanism_type"] = "Alerta de Inflexão"
            let["big_idea_type"] = "Alerta de Risco Iminente"
        elif "de r$ 500" in title or "aluguéis" in title or "boom" in title or "megaonda" in title or "milionário" in title:
            let["unique_mechanism_type"] = "Contraste de Assimetria"
            let["big_idea_type"] = "Oportunidade Oculta"
        elif "segredo" in sub or "médicos e advogados" in title or "gerente do banco" in title or "inconveniente" in title:
            let["unique_mechanism_type"] = "Inimigo Oculto"
            let["big_idea_type"] = "Revelação de Bastidores"
        elif "como ler" in title or "vantagem intelectual" in title or "mesa da cozinha" in title or "sistema" in sub or "suíços" in title:
            let["unique_mechanism_type"] = "Alavanca de Eficiência"
            let["big_idea_type"] = "Transformação em 1ª Pessoa"
        elif "american express" in title or "convite" in title or "economist" in title or "piano" in title:
            let["unique_mechanism_type"] = "Prova Irrefutável"
            let["big_idea_type"] = "Comparativo Injusto"
        else:
            let["unique_mechanism_type"] = "Desmistificação Tática"
            let["big_idea_type"] = "Oportunidade Oculta"

    print(f"Total de cartas mestres preservadas: {len(letters)}")
    return letters


def build_curated_assets():
    """Constroi os 80 ativos autorais a partir das 20 obras-primas."""
    hooks = []
    scripts = []
    carousels = []
    ads = []

    for item in ELITE_MASTERPIECES:
        source_title = item["source_letter_title"]
        author = item["author"]
        niche = item["niche"]
        mech_type = item["unique_mechanism_type"]
        big_idea_type = item["big_idea_type"]
        framework = item["framework"]
        emotion = item["primary_emotion"]
        big_idea = item["big_idea"]
        hook_summary = item["hook_summary"]

        # 1. GANCHO (HOOK)
        hook_obj = {
            "title": f"Gancho: {item['title']} — [{author.split('/')[0].strip()}]",
            "category": "Ganchos",
            "source_category": "Ganchos",
            "item_type": "hook",
            "niche": niche,
            "product_type": "Template de Gancho Autoral",
            "offer_type": "Atração Orgânica",
            "awareness_level": "Problem Aware",
            "framework": framework,
            "primary_emotion": emotion,
            "unique_mechanism_type": mech_type,
            "big_idea_type": big_idea_type,
            "unique_mechanism": mech_type,
            "big_idea": big_idea,
            "hook": hook_summary,
            "key_lessons": [
                f"Quebra de crença ancorada em {mech_type}",
                f"Aplicação direta do princípio de {framework}",
                "Desdobramento para múltiplos nichos práticos"
            ],
            "why_it_worked": f"Adaptação autoral sênior da clássica tese de {source_title}.",
            "author": author,
            "source_file": source_title,
            "full_text": item["hook_body"].strip(),
            "tags": ["Gancho", "Autoral", mech_type, big_idea_type, niche]
        }
        hooks.append(hook_obj)

        # 2. ROTEIRO (SCRIPT)
        script_obj = {
            "title": f"Roteiro Reels: {item['title']} ({author.split('/')[0].strip()})",
            "category": "Roteiros",
            "source_category": "Roteiros",
            "item_type": "script",
            "niche": niche,
            "product_type": "Roteiro de Vídeo Vertical Gravável",
            "offer_type": "Conteúdo de Autoridade",
            "awareness_level": "Problem Aware",
            "framework": framework,
            "primary_emotion": emotion,
            "unique_mechanism_type": mech_type,
            "big_idea_type": big_idea_type,
            "unique_mechanism": mech_type,
            "big_idea": big_idea,
            "hook": hook_summary,
            "key_lessons": [
                "Gancho em movimento sem saudações lentas",
                "Desenvolvimento com tensão dramática e direção de cena real",
                "Fechamento cirúrgico de autoridade com saída limpa"
            ],
            "why_it_worked": f"Engenharia reversa em vídeo vertical baseada em {source_title}.",
            "author": author,
            "source_file": source_title,
            "full_text": item["script_body"].strip(),
            "tags": ["Roteiro", "Reels", mech_type, big_idea_type, niche]
        }
        scripts.append(script_obj)

        # 3. CARROSSEL (CAROUSEL)
        carousel_obj = {
            "title": f"Carrossel: {item['title']} (8 Lâminas)",
            "category": "Carrosséis",
            "source_category": "Carrosséis",
            "item_type": "carousel",
            "niche": niche,
            "product_type": "Ensaio Visual Editorial",
            "offer_type": "Conteúdo Salvável",
            "awareness_level": "Problem Aware",
            "framework": framework,
            "primary_emotion": emotion,
            "unique_mechanism_type": mech_type,
            "big_idea_type": big_idea_type,
            "unique_mechanism": mech_type,
            "big_idea": big_idea,
            "hook": hook_summary,
            "key_lessons": [
                "Capa de alto contraste com gancho de quebra de crença",
                "Atrito de swipe zero entre lâminas com micro-ganchos contínuos",
                "Lâmina 7 com síntese memorável para print e repost"
            ],
            "why_it_worked": f"Ensaio visual lâmina a lâmina inspirado em {source_title}.",
            "author": author,
            "source_file": source_title,
            "full_text": item["carousel_body"].strip(),
            "tags": ["Carrossel", "Instagram", mech_type, big_idea_type, niche]
        }
        carousels.append(carousel_obj)

        # 4. ANÚNCIO (AD)
        ad_obj = {
            "title": f"Anúncio: {item['title']} — Meta Ads",
            "category": "Anúncios",
            "source_category": "Anúncios",
            "item_type": "ad",
            "niche": niche,
            "product_type": "Copy de Resposta Direta para Tráfego Pago",
            "offer_type": "Distribuição & Aquisição",
            "awareness_level": "Problem Aware",
            "framework": framework,
            "primary_emotion": emotion,
            "unique_mechanism_type": mech_type,
            "big_idea_type": big_idea_type,
            "unique_mechanism": mech_type,
            "big_idea": big_idea,
            "hook": hook_summary,
            "key_lessons": [
                "Ângulo jornalístico ou confessional que vence a cegueira de banners",
                "Corpo de copy focado na quebra da objeção primária",
                "Diretrizes técnicas de segmentação e criativo visual"
            ],
            "why_it_worked": f"Estratégia de resposta direta para tráfego pago baseada em {source_title}.",
            "author": author,
            "source_file": source_title,
            "full_text": item["ad_body"].strip(),
            "tags": ["Anúncio", "Meta Ads", mech_type, big_idea_type, niche]
        }
        ads.append(ad_obj)

    print(f"Total de Ganchos de Elite: {len(hooks)}")
    print(f"Total de Roteiros de Elite: {len(scripts)}")
    print(f"Total de Carrosséis de Elite: {len(carousels)}")
    print(f"Total de Anúncios de Elite: {len(ads)}")

    return hooks, scripts, carousels, ads


def execute_build():
    print("=== INICIANDO CONSTRUÇÃO DO ACERVO DE ELITE ORION ===")
    letters = load_master_letters()
    hooks, scripts, carousels, ads = build_curated_assets()

    total_catalog = letters + hooks + scripts + carousels + ads
    print(f"\nTotal consolidado do acervo: {len(total_catalog)} itens")
    print(f"  -> Cartas Mestres (Swipe File): {len(letters)}")
    print(f"  -> Ganchos Autorais: {len(hooks)}")
    print(f"  -> Roteiros de Vídeo: {len(scripts)}")
    print(f"  -> Carrosséis Editoriais: {len(carousels)}")
    print(f"  -> Anúncios de Resposta Direta: {len(ads)}")

    # 1. Sincronizar com Neon PostgreSQL
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL nao encontrada!")
        return

    print("\nConectando ao Neon PostgreSQL...")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()

    cur.execute("DELETE FROM library_items;")
    conn.commit()
    print("Tabela library_items limpa.")

    insert_sql = """
    INSERT INTO library_items (
        tenant_id, item_type, title, description, body_text, category,
        tags, original_author, source_url, rights_status, metadata_json, is_active, created_at, updated_at
    ) VALUES (
        NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, NOW(), NOW()
    );
    """

    for item in total_catalog:
        tags_json = json.dumps(item.get("tags", []), ensure_ascii=False)
        meta_json = json.dumps({
            "source_folder": item.get("source_category") or item.get("category"),
            "niche": item.get("niche"),
            "product_type": item.get("product_type"),
            "offer_type": item.get("offer_type"),
            "awareness_level": item.get("awareness_level"),
            "framework": item.get("framework"),
            "primary_emotion": item.get("primary_emotion"),
            "big_idea": item.get("big_idea"),
            "hook": item.get("hook"),
            "unique_mechanism": item.get("unique_mechanism"),
            "unique_mechanism_type": item.get("unique_mechanism_type"),
            "big_idea_type": item.get("big_idea_type"),
            "key_lessons": item.get("key_lessons", []),
            "source_file": item.get("source_file"),
            "author": item.get("author")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            item.get("item_type", "letter"),
            item["title"],
            item.get("big_idea", item["title"]),
            item.get("full_text", ""),
            item.get("category", "Swipe File"),
            tags_json,
            item.get("author", "Mestre"),
            None,
            "curated_internal",
            meta_json
        ))

    conn.commit()
    print(f"Sucesso! {len(total_catalog)} itens inseridos no Neon PostgreSQL.")

    cur.execute("SELECT category, item_type, COUNT(*) FROM library_items GROUP BY category, item_type ORDER BY count DESC;")
    for row in cur.fetchall():
        print(f"  {row[0]} ({row[1]}): {row[2]} itens")
    conn.close()

    # 2. Salvar nos catalogos locais JSON
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(total_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {CATALOG_PATH}")

    with open(FRONTEND_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(total_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {FRONTEND_CATALOG_PATH}")

    print("\nProcesso concluido com sucesso!")


if __name__ == "__main__":
    execute_build()
