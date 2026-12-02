import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\oxford_48_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m1_idx = None
m2_idx = None
m3_idx = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        m1_idx = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        m2_idx = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        m3_idx = i

header_text = "\n".join(lines[:m1_idx]).strip()
m1_text = "\n".join(lines[m1_idx:m2_idx]).strip()
m2_text = "\n".join(lines[m2_idx:m3_idx]).strip()
m3_text = "\n".join(lines[m3_idx:]).strip()

body_text = header_text + "\n\n" + m1_text
study_text = m2_text
practical_implementation = m3_text

def get_topic_range(start_topic_num, end_topic_num=None):
    start_pat = rf'^{start_topic_num}\.\s+'
    end_pat = rf'^{end_topic_num}\.\s+' if end_topic_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_idx:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

# Derivatives text slices
deriv_3740_text = get_topic_range(22, 23) + "\n\n" + get_topic_range(29, 30)
deriv_3741_text = get_topic_range(34, 35) + "\n\n" + get_topic_range(35, 36) + "\n\n" + get_topic_range(36, 37)
deriv_3742_text = get_topic_range(32, 33) + "\n\n" + get_topic_range(33, 34)
deriv_3743_text = (get_topic_range(27, 28) + "\n\n" + 
                   get_topic_range(28, 29) + "\n\n" + 
                   get_topic_range(30, 31) + "\n\n" + 
                   get_topic_range(31, 32) + "\n\n" + 
                   get_topic_range(37, 38))
deriv_3744_text = get_topic_range(23, 27) + "\n\n" + get_topic_range(38, 43)

print("Derivatives char counts:")
print("3740 (hook):", len(deriv_3740_text))
print("3741 (carousel):", len(deriv_3741_text))
print("3742 (ad):", len(deriv_3742_text))
print("3743 (letter/offer):", len(deriv_3743_text))
print("3744 (script/editorial):", len(deriv_3744_text))

# Metadata definitions
common_target_niches = [
    "Comunidades Executivas, Clubes de Negócios e Associações de Líderes",
    "Consultorias Financeiras, Family Offices e Gestão Patrimonial",
    "Estúdios de Branding, Identidade Estratégica e Posicionamento B2B",
    "Assinaturas de Inteligência de Mercado, Research e Relatórios Confidenciais",
    "Educação Executiva, Masterminds e Mentorias Estratégicas"
]

common_framework = "Bookalog, Fictional Narrative, Private Briefing, Patriotic Appeal, Nostalgia Appeal, Common Enemy, Loss Aversion, Interview Structure, Mutual Protection, 9 Levels of Wealth, 3-Phase Strategy, Chapter-Based Selling"

key_takeaways_list = [
    "Bookalog como Formato de Autoridade: Disfarçar uma peça de resposta direta como um livro impresso (com capa, sumário, capítulos e prefácio) eleva o status percebido e reduz imediatamente a resistência de vendas.",
    "Fictional Narrative & Diálogo Privado: Usar uma conversa privada entre três personagens veteranos (Cooke, Ruttledge, Breckinridge) faz o leitor se sentir um observador privilegiado de segredos financeiros exclusivos.",
    "Aversão à Perda e Inimigo Comum: A narrativa ancora o medo na inflação, tributação excessiva e volatilidade do mercado, apresentando o clube como um porto seguro contra ameaças externas.",
    "Mutual Protection & Pertencimento: Transforma a oferta em algo muito maior que um boletim financeiro: o leitor não compra conselhos, junta-se a uma irmandade de mútua proteção patrimonial.",
    "Capítulos Orientados a Benefícios: O sumário vende antes do texto; cada título de capítulo formula uma promessa concreta de riqueza ou segurança, gerando curiosity gaps contínuos.",
    "Metodologia em Três Fases: Estrutura a jornada de riqueza de forma didática (Fundação/Segurança -> Multiplicação Seletiva -> Preservação Soberana), tornando a ambição viável.",
    "Nove Níveis de Riqueza: Desmembra o conceito genérico de prosperidade em nove direitos e dimensões específicas, permitindo que qualquer leitor encontre sua dor e objetivo imediato.",
    "Transição Sutil da Narrativa para a Associação: A história constrói o desejo e a urgência antes de revelar a existência da organização, fazendo com que a associação pareça o único passo lógico."
]

actionable_steps_list = [
    "Definir a causa central e os princípios da organização que unem o público além do produto comercial.",
    "Estruturar a narrativa de briefing privado com personagens ou porta-vozes representativos do mercado.",
    "Construir o formato bookalog com sumário de capítulos desenhados em torno de benefícios concretos.",
    "Formular a metodologia do serviço em três fases claras (Diagnóstico/Segurança, Expansão, Blindagem).",
    "Desmembrar o benefício principal em níveis ou direitos específicos para facilitar a identificação do cliente.",
    "Estruturar a oferta de associação com âncora em inteligência coletiva, relatórios e proteção mútua.",
    "Desenvolver linha editorial em 8 pilares sob diretriz de tom sóbrio e autoridade institucional.",
    "Implementar automação de 6 e-mails de relacionamento e conduzir testes A/B de posicionamento e retenção."
]

framework_breakdown_obj = {
    "core_framework": "Bookalog + Fictional Narrative Briefing + 3-Phase Strategy + Membership Engine",
    "conversion_flow": "Cenário & Inimigo Comum -> Diálogo Privado dos Fundadores -> Demonstração por Capítulos -> 3 Fases & 9 Níveis -> Convite de Associação ao Clube",
    "retention_mechanics": "Comunidade privada de mútua proteção, inteligência coletiva contínua, boletins confidenciais e eventos exclusivos",
    "psychological_drivers": "Aversão à perda patrimonial, necessidade de proteção contra o sistema, orgulho de pertencer a um círculo seleto e direito moral à riqueza"
}

# 2. Database Connection and Updates
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Update Letter 3428 in library_items
letter_id = 3428
letter_title = "The Oxford Club: A Man's Right to Wealth — O Direito de um Homem à Riqueza (AWAI #48)"
letter_desc = "Bookalog clássico de 6 páginas da AWAI Direct Mail Hall of Fame, escrito por Lee Troxler para o The Oxford Club, promovendo o livro A Man's Right to Wealth e a associação exclusiva ao clube por meio de narrativa ficcional, briefing privado e proteção mútua."
letter_author = "Lee Troxler / The Oxford Club / AWAI Direct Mail Hall of Fame"
letter_tags = [
    "The Oxford Club",
    "Lee Troxler",
    "AWAI Hall of Fame",
    "Bookalog",
    "Fictional Narrative",
    "Private Briefing",
    "Mutual Protection",
    "Membership",
    "Proteção Patrimonial",
    "Storytelling"
]

letter_meta = {
    "source_file": "37. smpl_HoF_cw_48.pdf",
    "category": "Hall da Fama",
    "source_category": "1. Filtro_ Hall da Fama",
    "item_type": "letter",
    "niche": "Finanças, Investimentos e Proteção Patrimonial",
    "product_type": "Bookalog & Associação / Membership a Clube Privado de Investimento",
    "offer_type": "Core Offer / Bookalog de Aquisição de Membros",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": common_framework,
    "primary_emotion": "Aversão à Perda, Desejo de Proteção e Pertencimento Exclusivo",
    "big_idea": "A preservação e a construção de riqueza não são concessões ou sorte, mas um direito legítimo que precisa ser defendido, estruturado e protegido coletivamente em um círculo exclusivo.",
    "hook": "O Oxford Club Apresenta: O Direito de um Homem à Riqueza — Como dominar qualquer situação e prosperar em grande escala.",
    "unique_mechanism": "Bookalog Ficcional + Estrutura de Entrevista Secreta + Metodologia em 3 Fases + 9 Níveis de Riqueza",
    "key_lessons": key_takeaways_list,
    "target_niches": common_target_niches,
    "tags": letter_tags
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        original_author = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = %s
""", (
    letter_title,
    letter_desc,
    letter_author,
    body_text,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_meta, ensure_ascii=False),
    letter_id
))
print("Updated library_items row 3428.")

# Upsert Study 34 in library_item_studies
study_id = 34
study_title = "Estudo Estratégico & Engenharia de Pertencimento: The Oxford Club — A Man's Right to Wealth (Letter #48)"
study_meta = {
    "source_file": "37. smpl_HoF_cw_48.pdf",
    "library_item_id": letter_id,
    "framework": common_framework,
    "big_idea": letter_meta["big_idea"],
    "hook": letter_meta["hook"],
    "unique_mechanism": letter_meta["unique_mechanism"],
    "target_niches": common_target_niches,
    "key_takeaways": key_takeaways_list,
    "actionable_steps": actionable_steps_list,
    "framework_breakdown": framework_breakdown_obj
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = EXCLUDED.library_item_id,
        title = EXCLUDED.title,
        study_text = EXCLUDED.study_text,
        practical_implementation = EXCLUDED.practical_implementation,
        key_takeaways = EXCLUDED.key_takeaways,
        actionable_steps = EXCLUDED.actionable_steps,
        framework_breakdown = EXCLUDED.framework_breakdown,
        target_niches = EXCLUDED.target_niches,
        metadata_json = EXCLUDED.metadata_json,
        updated_at = NOW()
""", (
    study_id,
    letter_id,
    study_title,
    study_text,
    practical_implementation,
    json.dumps(key_takeaways_list, ensure_ascii=False),
    json.dumps(actionable_steps_list, ensure_ascii=False),
    json.dumps(framework_breakdown_obj, ensure_ascii=False),
    json.dumps(common_target_niches, ensure_ascii=False),
    json.dumps(study_meta, ensure_ascii=False)
))
print("Upserted library_item_studies row 34.")

# Insert 5 Derivatives into library_items
derivatives = [
    {
        "id": 3740,
        "title": "Ganchos: O Direito à Riqueza, Conversa Privada & Mecanismo de Pertencimento — [The Oxford Club / Lee Troxler]",
        "item_type": "hook",
        "description": "Cinco variações de ganchos de alta conversão (curiosidade, perda, valor, proteção mútua e bastidor) e o mecanismo de pertencimento (causa compartilhada, valores, linguagem, experiência e reconhecimento) baseados na carta #48.",
        "body_text": deriv_3740_text,
        "tags": ["Ganchos", "Bookalog", "Fictional Narrative", "Pertencimento", "Mutual Protection", "The Oxford Club", "Lee Troxler"]
    },
    {
        "id": 3741,
        "title": "Carrossel: O Direito à Riqueza e Proteção Patrimonial (12 Slides) & Aplicações — [The Oxford Club / Lee Troxler]",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides para Instagram/LinkedIn ancorado na narrativa de proteção patrimonial e pertencimento, acompanhado de aplicações completas para Estúdio de Branding e Comunidade Executiva.",
        "body_text": deriv_3741_text,
        "tags": ["Carrossel", "12 Slides", "Bookalog", "Branding B2B", "Comunidade Executiva", "The Oxford Club"]
    },
    {
        "id": 3742,
        "title": "Anúncios: Template Entrevista, 3 Abordagens Curtas & Adaptações B2B — [The Oxford Club / Lee Troxler]",
        "item_type": "ad",
        "description": "Template completo de anúncio no formato narrativa de entrevista (diálogo entre sócios/fundadores), 3 variações curtas focadas em pertencimento e scripts prontos para Branding e Comunidade de Líderes.",
        "body_text": deriv_3742_text,
        "tags": ["Anúncios", "Interview Structure", "Private Briefing", "Copy Narrativa", "The Oxford Club", "Lee Troxler"]
    },
    {
        "id": 3743,
        "title": "Oferta: Associação em 3 Fases, Proteção Mútua & Matriz de Objeções — [The Oxford Club / Lee Troxler]",
        "item_type": "letter",
        "description": "Arquitetura comercial de associação a clube privado: modelo em 3 fases (Fundação, Multiplicação e Preservação), 9 níveis de riqueza, template de bookalog de 12 capítulos, estrutura de garantia e matriz de 10 objeções críticas.",
        "body_text": deriv_3743_text,
        "tags": ["Oferta", "Associação", "Three-Phase Strategy", "Nine Levels of Wealth", "Matriz de Objeções", "The Oxford Club"]
    },
    {
        "id": 3744,
        "title": "Linha Editorial: 8 Pilares de Pertencimento, Calendário de 6 Semanas & Sequência de 6 E-mails — [The Oxford Club / Lee Troxler]",
        "item_type": "script",
        "description": "Plano editorial institucional: 11 linhas argumentativas, 8 pilares editoriais, diretriz de tom sóbrio, calendário de 6 semanas, funil de aquisição, sequência de 6 e-mails de relacionamento, testes A/B, plano de 12 etapas e checklist completo.",
        "body_text": deriv_3744_text,
        "tags": ["Linha Editorial", "Calendário Editorial", "Pertencimento", "Email Marketing", "Comunidade", "The Oxford Club", "Lee Troxler"]
    }
]

for d in derivatives:
    d_meta = {
        "source_file": "37. smpl_HoF_cw_48.pdf",
        "parent_item_id": letter_id,
        "framework": common_framework,
        "target_niches": common_target_niches,
        "tags": d["tags"]
    }
    cur.execute("""
        INSERT INTO library_items (
            id, title, item_type, description, original_author, body_text,
            tags, metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        ON CONFLICT (id) DO UPDATE SET
            title = EXCLUDED.title,
            item_type = EXCLUDED.item_type,
            description = EXCLUDED.description,
            original_author = EXCLUDED.original_author,
            body_text = EXCLUDED.body_text,
            tags = EXCLUDED.tags,
            metadata_json = EXCLUDED.metadata_json,
            updated_at = NOW()
    """, (
        d["id"],
        d["title"],
        d["item_type"],
        d["description"],
        letter_author,
        d["body_text"],
        json.dumps(d["tags"], ensure_ascii=False),
        json.dumps(d_meta, ensure_ascii=False)
    ))
    print(f"Upserted derivative {d['id']} ({d['item_type']}).")

conn.commit()
cur.close()
conn.close()
print("PostgreSQL operations completed successfully.")

# 3. Update JSON Catalogs
catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

# Build catalog item for Letter 3428
letter_catalog_item = {
    "id": 3428,
    "title": letter_title,
    "category": "Hall da Fama",
    "source_category": "1. Filtro_ Hall da Fama",
    "item_type": "letter",
    "niche": "Finanças, Investimentos e Proteção Patrimonial",
    "product_type": "Bookalog & Associação / Membership a Clube Privado de Investimento",
    "offer_type": "Core Offer / Bookalog de Aquisição de Membros",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": common_framework,
    "primary_emotion": "Aversão à Perda, Desejo de Proteção e Pertencimento Exclusivo",
    "big_idea": letter_meta["big_idea"],
    "hook": letter_meta["hook"],
    "unique_mechanism": letter_meta["unique_mechanism"],
    "key_lessons": key_takeaways_list,
    "tags": letter_tags,
    "author": letter_author,
    "source_file": "37. smpl_HoF_cw_48.pdf",
    "full_text": f"{letter_title}\n\n{text}",
    "target_niches": common_target_niches
}

# Build derivative catalog items
derivative_catalog_items = []
for d in derivatives:
    derivative_catalog_items.append({
        "id": d["id"],
        "title": d["title"],
        "category": "Derivados & Aplicações",
        "source_category": "1. Filtro_ Hall da Fama",
        "item_type": d["item_type"],
        "niche": "Finanças, Investimentos e Proteção Patrimonial",
        "product_type": "Framework Prático & Ativo de Conversão",
        "offer_type": "Ativo Derivado / Swipefile de Implementação",
        "awareness_level": "Problem Aware / Solution Aware",
        "framework": common_framework,
        "primary_emotion": "Aversão à Perda, Desejo de Proteção e Pertencimento Exclusivo",
        "big_idea": letter_meta["big_idea"],
        "hook": letter_meta["hook"],
        "unique_mechanism": letter_meta["unique_mechanism"],
        "key_lessons": key_takeaways_list,
        "tags": d["tags"],
        "author": letter_author,
        "source_file": "37. smpl_HoF_cw_48.pdf",
        "full_text": d["body_text"],
        "target_niches": common_target_niches
    })

for cp in catalog_paths:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Replace placeholder at index 24 (or search by title / id)
    replaced = False
    for i, item in enumerate(cat):
        if item.get('id') == 3428 or "Carta #48" in item.get('title', ''):
            cat[i] = letter_catalog_item
            replaced = True
            print(f"Replaced placeholder at index {i} in {cp}")
            break
    
    if not replaced:
        cat.append(letter_catalog_item)
        print(f"Appended letter 3428 to {cp}")
    
    # Remove any pre-existing derivatives with IDs 3740-3744
    cat = [item for item in cat if item.get('id') not in [3740, 3741, 3742, 3743, 3744]]
    # Append derivatives
    cat.extend(derivative_catalog_items)
    
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully updated {cp}. Total items: {len(cat)}")

print("All tasks completed successfully!")
