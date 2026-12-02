import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de U.S. School of Music Letter #38 — John Caples...")
    
    with open('scratch/us_school_music_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    m1_idx = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO TRADUZIDA')
    m2_idx = raw_text.find('MÓDULO 2 — DEBRIEFING E ESTUDO ESTRATÉGICO')
    m3_idx = raw_text.find('MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA')

    if m2_idx == -1 or m3_idx == -1:
        print("[ERRO] Não foi possível localizar os marcadores dos módulos no texto!")
        sys.exit(1)

    body_text = raw_text[:m2_idx].strip()
    study_text = raw_text[m2_idx:m3_idx].strip()
    practical_text = raw_text[m3_idx:].strip()

    print(f"Body text (Anúncio Traduzido): {len(body_text)} caracteres")
    print(f"Study text (Debriefing): {len(study_text)} caracteres")
    print(f"Practical text (Implementação): {len(practical_text)} caracteres")

    # Derivative slices
    s32_idx = raw_text.find('3.2. Cinco variações de gancho')
    s33_idx = raw_text.find('3.3. Nove linhas argumentativas')
    s34_idx = raw_text.find('3.4. Linha editorial: sete pilares')
    s36_idx = raw_text.find('3.6. Mecanismo de oferta original')
    s38_idx = raw_text.find('3.8. Template completo de anúncio — estrutura John Caples')
    s39_idx = raw_text.find('3.9. Templates por canal')
    s310_idx = raw_text.find('3.10. Template de carrossel — 12 slides')
    s311_idx = raw_text.find('3.11. Exemplo completo de aplicação — estúdio de branding')
    s312_idx = raw_text.find('3.12. Adaptação para diferentes segmentos')

    ganchos_body = raw_text[s32_idx:s33_idx].strip()
    editorial_body = raw_text[s34_idx:s36_idx].strip()

    # Oferta + Garantia + The Big Push
    oferta_garantia = raw_text[s36_idx:s38_idx].strip()
    s315_idx = raw_text.find('3.15. The Big Push: construção do fechamento')
    s316_idx = raw_text.find('3.16. Funil de aquisição inspirado na carta')
    the_big_push = raw_text[s315_idx:s316_idx].strip()
    oferta_body = oferta_garantia + "\n\n---\n\n" + the_big_push

    # Exemplo aplicado branding
    exemplo_branding = raw_text[s311_idx:s312_idx].strip()
    ex_anuncio_idx = exemplo_branding.find('Anúncio preenchido')
    ex_carrossel_idx = exemplo_branding.find('Carrossel preenchido — 10 slides')

    if ex_anuncio_idx != -1 and ex_carrossel_idx != -1:
        anuncio_exemplo = exemplo_branding[ex_anuncio_idx:ex_carrossel_idx].strip()
        carrossel_exemplo = exemplo_branding[ex_carrossel_idx:].strip()
    else:
        anuncio_exemplo = ""
        carrossel_exemplo = ""

    anuncios_templates = raw_text[s38_idx:s310_idx].strip()
    anuncio_body = anuncios_templates + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + anuncio_exemplo

    carrossel_template = raw_text[s310_idx:s311_idx].strip()
    carrossel_body = carrossel_template + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + carrossel_exemplo

    key_takeaways = [
        "Headline de Contraste e Curiosidade Extrema ('They Laughed When I Sat Down at the Piano, But When I Started to Play!'): A mais célebre abertura da história do copywriting, combinando constrangimento social inicial com uma reviravolta de triunfo e admiração.",
        "First-Person Storytelling Imersivo: O protagonista Jack relata suas sensações, o ceticismo dos amigos e os detalhes da cena, transportando o leitor para o epicentro da experiência desejada.",
        "Show, Don’t Tell Cinematográfico: Em vez de alegar qualidade, dramatiza ações observáveis — o lenço de seda no piano, o banco giratório, o silêncio atônito da sala e os aplausos finais.",
        "Mistério e Revelação Diferida: O resultado extraordinário é demonstrado muito antes de o método (U.S. School of Music) ser sequer mencionado, despertando o desejo pela causa antes da apresentação do produto.",
        "Desconstrução da Crença Limitante de 'Talento Nato': Desmistifica a barreira de entrada da música provando que qualquer pessoa comum pode tocar com facilidade através de um método por correspondência sem professor presencial.",
        "Ampliação de Mercado por Catálogo de Instrumentos: Apresenta um quadro com dezenas de instrumentos, personalizando a porta de entrada para qualquer preferência individual sem alterar a oferta pedagógica.",
        "Lead Magnet Demonstrativo de Fricção Zero: Oferta de um livreto gratuito ('Music Lessons in Your Own Home'), Lição Demonstrativa e Teste de Habilidade Musical sem custo nem compromisso.",
        "The Big Push (O Grande Empurrão Final): Conclusão com chamada para ação urgente, específica e focada no envio do cupom destacável para iniciar a jornada musical."
    ]

    actionable_steps = [
        "1. Estruturar a narrativa de vendas em torno de uma cena de contraste social: da dúvida ou riso inicial dos céticos ao aplauso e reconhecimento final.",
        "2. Contar a história em primeira pessoa, permitindo que o público se projete na vulnerabilidade e no triunfo do personagem.",
        "3. Substituir afirmações genéricas de competência por detalhes cênicos visuais (Show, Don’t Tell).",
        "4. Demonstrar a transformação e o resultado antes de revelar o nome ou as especificações do produto/método.",
        "5. Identificar e atacar a principal crença limitante do público (ex: falta de talento, tempo ou experiência prévia).",
        "6. Criar uma oferta de entrada de baixo atrito (aula demonstrativa, diagnóstico ou guia) para que o prospect experimente o método sem risco.",
        "7. Apresentar um leque de aplicações ou opções na mesma metodologia para que o cliente sinta liberdade de escolha.",
        "8. Executar 'The Big Push' no fechamento: uma convocação clara, imperativa e apoiada na ausência de obrigação inicial.",
        "9. Desenvolver uma sequência de relacionamento pós-captura que continue nutrindo a autoconfiança do lead através de pequenas vitórias."
    ]

    framework_breakdown = {
        "fase_1_historia_de_contraste_e_triunfo": {
            "nome": "Narrativa em Primeira Pessoa, Ceticismo e Reviravolta",
            "elementos": [
                "Headline de contraste 'Eles riram quando me sentei ao piano...'",
                "Ceticismo aberto dos amigos e comentários irônicos",
                "Show, don't tell: o lenço de seda, o banco giratório e a Sonata ao Luar",
                "Silêncio atônito seguido de aplausos, entusiasmo e felicitações"
            ]
        },
        "fase_2_revelacao_do_metodo_e_facilidade": {
            "nome": "Mistério Revelado, Facilidade e Quebra de Crenças",
            "elementos": [
                "A revelação: aprendizado por correspondência sem professor presencial",
                "Ausência de escalas maçantes ou exercícios exaustivos",
                "Desmistificação do mito do talento especial (acessível a qualquer pessoa)",
                "Quadro de seleção de instrumentos para personalização da escolha"
            ]
        },
        "fase_3_lead_magnet_e_the_big_push": {
            "nome": "Lição Demonstrativa Gratuita e Fechamento com Urgência",
            "elementos": [
                "Livreto gratuito com introdução do Dr. Frank Crane",
                "Lição Demonstrativa e Teste de Habilidade Musical sem custo nem compromisso",
                "Promessa de custo mínimo diário ('alguns centavos por dia')",
                "The Big Push: formulário de resposta imediata com oferta especial limitada"
            ]
        }
    }

    target_niches = [
        "Escolas de Música, Cursos de Arte, Idiomas e Formações Práticas",
        "Estúdios de Branding, Posicionamento e Identidade Visual",
        "Treinamentos Profissionais, Mentorias de Carreira e Habilidades Comportamentais",
        "Plataformas EdTech, Cursos Online e Infoprodutos Educacionais",
        "Serviços Especializados B2B e Consultorias com Ofertas Demonstrativas"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. DATABASE UPDATES
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, title, metadata_json FROM library_items WHERE id = 3420")).fetchone()
        if not res:
            print("[ERRO] Item 3420 não existe no banco!")
            sys.exit(1)

        meta_3420 = dict(res[2] or {})
        meta_3420.update({
            "author": "John Caples / AWAI Hall of Fame",
            "source_file": "28. smpl_HoF_cw_38.pdf",
            "letter_number": 38,
            "total_pages": 1,
            "has_transcription": True,
            "transcription_status": "completed",
            "has_commented_study": True,
            "study_summary": "Estudo analítico e prático da mais celebrada peça de John Caples: a anatomia da headline de contraste, storytelling em primeira pessoa, dramatização Show Don't Tell, desmistificação de talento nato, oferta de lição demonstrativa e adaptação para consultoria e branding.",
            "last_transcribed_at": now_iso
        })

        tags_3420 = ["John Caples", "U.S. School of Music", "AWAI Hall of Fame", "Educação", "Storytelling", "Contraste Social", "Space Ad", "Lead Magnet"]

        conn.execute(
            text("""
                UPDATE library_items
                SET title = :title,
                    original_author = :author,
                    description = :description,
                    body_text = :body,
                    tags = :tags,
                    metadata_json = :meta,
                    updated_at = NOW()
                WHERE id = 3420
            """),
            {
                "title": "U.S. School of Music: Eles Riram Quando Me Sentei ao Piano — John Caples (AWAI #38)",
                "author": "John Caples / AWAI Hall of Fame",
                "description": "O anúncio narrativo mais famoso da história da publicidade: headline de contraste e curiosidade, narrativa em primeira pessoa de triunfo social, quebra de crença de talento e lead magnet demonstrativo.",
                "body": body_text,
                "tags": json.dumps(tags_3420, ensure_ascii=False),
                "meta": json.dumps(meta_3420, ensure_ascii=False)
            }
        )
        print("[DB OK] Item 3420 atualizado.")

        # Update or Insert study
        study_meta = {
            "letter_number": 38,
            "source": "AWAI Direct Mail Hall of Fame",
            "original_file": "28. smpl_HoF_cw_38.pdf",
            "author": "John Caples",
            "pages": 1,
            "letter_char_count": len(body_text),
            "study_char_count": len(study_text),
            "practical_char_count": len(practical_text),
            "updated_at": now_iso
        }

        study_exists = conn.execute(text("SELECT id FROM library_item_studies WHERE library_item_id = 3420")).fetchone()
        if study_exists:
            conn.execute(
                text("""
                    UPDATE library_item_studies
                    SET title = :title,
                        study_text = :study_text,
                        practical_implementation = :practical_implementation,
                        key_takeaways = :key_takeaways,
                        actionable_steps = :actionable_steps,
                        framework_breakdown = :framework_breakdown,
                        target_niches = :target_niches,
                        metadata_json = :metadata_json,
                        updated_at = NOW()
                    WHERE library_item_id = 3420
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: U.S. School of Music — Eles Riram Quando Me Sentei ao Piano (Letter #38)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Estudo existente atualizado para item 3420.")
        else:
            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown, target_niches,
                        metadata_json, created_at, updated_at
                    ) VALUES (
                        3420, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown, :target_niches,
                        :metadata_json, NOW(), NOW()
                    )
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: U.S. School of Music — Eles Riram Quando Me Sentei ao Piano (Letter #38)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Novo estudo inserido para item 3420.")

        # Derivatives definition
        derivatives = [
            {
                "id": 3695,
                "title": "Gancho: Contraste Social & Superação de Ceticismo — [John Caples]",
                "category": "Ganchos",
                "item_type": "hook",
                "description": "5 variações de abertura de alto impacto (Contraste Social, Quebra de Crença Limitante, Desejo Antigo, Mecanismo Simplificado, Experiência Antes da Compra) extraídas da Carta #38.",
                "tags": ["John Caples", "U.S. School of Music", "Ganchos", "Implementação Prática"],
                "body_text": ganchos_body,
                "metadata_json": {
                    "source_file": "28. smpl_HoF_cw_38.pdf",
                    "parent_item_id": 3420,
                    "framework": "Contraste Social, Storytelling & The Big Push",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3696,
                "title": "Carrossel: Eles Duvidaram Quando Comecei (12 Lâminas)",
                "category": "Carrosséis",
                "item_type": "carousel",
                "description": "Roteiro completo de carrossel em 12 lâminas (Contraste Inicial, Crença Limitante, Ação, Revelação, Mecanismo e The Big Push) com exemplo aplicado de branding.",
                "tags": ["John Caples", "U.S. School of Music", "Carrosséis", "Implementação Prática"],
                "body_text": carrossel_body,
                "metadata_json": {
                    "source_file": "28. smpl_HoF_cw_38.pdf",
                    "parent_item_id": 3420,
                    "framework": "Contraste Social, Storytelling & The Big Push",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3697,
                "title": "Anúncio: A Narrativa Clássica de Caples — Meta Ads, Vídeo e E-mail",
                "category": "Anúncios",
                "item_type": "ad",
                "description": "Templates completos de anúncio no estilo John Caples (versão completa, Meta Ads curto, roteiro de vídeo e e-mail de aquisição) com exemplo aplicado de branding.",
                "tags": ["John Caples", "U.S. School of Music", "Anúncios", "Implementação Prática"],
                "body_text": anuncio_body,
                "metadata_json": {
                    "source_file": "28. smpl_HoF_cw_38.pdf",
                    "parent_item_id": 3420,
                    "framework": "Contraste Social, Storytelling & The Big Push",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3698,
                "title": "Oferta: Lead Magnet Demonstrativo & The Big Push (Mecanismo U.S. School of Music)",
                "category": "Oferta",
                "item_type": "letter",
                "description": "Arquitetura completa de oferta de entrada gratuita (livreto, lição demonstrativa e teste de aptidão) e construção do fechamento de alto impacto (The Big Push).",
                "tags": ["John Caples", "U.S. School of Music", "Oferta", "Implementação Prática"],
                "body_text": oferta_body,
                "metadata_json": {
                    "source_file": "28. smpl_HoF_cw_38.pdf",
                    "parent_item_id": 3420,
                    "framework": "Contraste Social, Storytelling & The Big Push",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3699,
                "title": "Linha Editorial: Do Ceticismo ao Reconhecimento em 7 Pilares (John Caples)",
                "category": "Linha Editorial",
                "item_type": "script",
                "description": "Estratégia editorial contínua em 7 pilares com calendário de 4 semanas baseada na dramatização de desejos reprimidos e quebra de crenças limitantes.",
                "tags": ["John Caples", "U.S. School of Music", "Linha Editorial", "Implementação Prática"],
                "body_text": editorial_body,
                "metadata_json": {
                    "source_file": "28. smpl_HoF_cw_38.pdf",
                    "parent_item_id": 3420,
                    "framework": "Contraste Social, Storytelling & The Big Push",
                    "target_niches": target_niches
                }
            }
        ]

        for d in derivatives:
            d_exists = conn.execute(text("SELECT id FROM library_items WHERE id = :id"), {"id": d["id"]}).fetchone()
            if d_exists:
                conn.execute(
                    text("""
                        UPDATE library_items
                        SET title = :title,
                            category = :category,
                            item_type = :item_type,
                            description = :description,
                            body_text = :body_text,
                            tags = :tags,
                            metadata_json = :metadata_json,
                            updated_at = NOW()
                        WHERE id = :id
                    """),
                    {
                        "id": d["id"],
                        "title": d["title"],
                        "category": d["category"],
                        "item_type": d["item_type"],
                        "description": d["description"],
                        "body_text": d["body_text"],
                        "tags": json.dumps(d["tags"], ensure_ascii=False),
                        "metadata_json": json.dumps(d["metadata_json"], ensure_ascii=False)
                    }
                )
                print(f"[DB OK] Derivado {d['id']} atualizado.")
            else:
                conn.execute(
                    text("""
                        INSERT INTO library_items (
                            id, title, category, item_type, description, body_text,
                            tags, metadata_json, created_at, updated_at
                        ) VALUES (
                            :id, :title, :category, :item_type, :description, :body_text,
                            :tags, :metadata_json, NOW(), NOW()
                        )
                    """),
                    {
                        "id": d["id"],
                        "title": d["title"],
                        "category": d["category"],
                        "item_type": d["item_type"],
                        "description": d["description"],
                        "body_text": d["body_text"],
                        "tags": json.dumps(d["tags"], ensure_ascii=False),
                        "metadata_json": json.dumps(d["metadata_json"], ensure_ascii=False)
                    }
                )
                print(f"[DB OK] Derivado {d['id']} inserido com sucesso.")

    # 2. CATALOG SYNCHRONIZATION
    catalog_files = [
        "output/swipefile_catalog.json",
        "frontend/public/data/swipefile_catalog.json"
    ]

    for cat_path in catalog_files:
        if not os.path.exists(cat_path):
            print(f"[AVISO] Arquivo {cat_path} não encontrado.")
            continue

        with open(cat_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        # Update primary item at index 16 or matching cw_38
        updated_primary = False
        for idx, entry in enumerate(catalog):
            source = str(entry.get("source_file", "")).lower()
            title = str(entry.get("title", "")).lower()
            eid = entry.get("id")

            if "cw_38" in source or "carta #38" in title or "school of music" in title or eid == 3420:
                entry["id"] = 3420
                entry["title"] = "U.S. School of Music: Eles Riram Quando Me Sentei ao Piano — John Caples (AWAI #38)"
                entry["author"] = "John Caples / AWAI Hall of Fame"
                entry["description"] = "O anúncio narrativo mais famoso da história da publicidade: headline de contraste e curiosidade, narrativa em primeira pessoa de triunfo social, quebra de crença de talento e lead magnet demonstrativo."
                entry["full_text"] = body_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_text
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 38,
                    "pages": 1,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(body_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_text),
                    "updated_at": now_iso
                }
                print(f"[CATALOG OK] Item principal 3420 atualizado no índice {idx} de {cat_path}")
                updated_primary = True
                break

        if not updated_primary:
            print(f"[ERRO] Não encontrou item principal para U.S. School of Music em {cat_path}")

        # Update or append derivatives
        existing_ids = {item.get("id"): idx for idx, item in enumerate(catalog) if item.get("id") is not None}

        for d in derivatives:
            entry_data = {
                "id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "type": d["item_type"],
                "author": "John Caples",
                "description": d["description"],
                "body_text": d["body_text"],
                "full_text": d["body_text"],
                "source_file": d["metadata_json"]["source_file"],
                "parent_item_id": d["metadata_json"]["parent_item_id"],
                "framework": d["metadata_json"]["framework"],
                "target_niches": d["metadata_json"]["target_niches"],
                "tags": d["tags"]
            }

            if d["id"] in existing_ids:
                catalog[existing_ids[d["id"]]] = entry_data
                print(f"[CATALOG OK] Derivado {d['id']} atualizado em {cat_path}")
            else:
                catalog.append(entry_data)
                print(f"[CATALOG OK] Derivado {d['id']} adicionado a {cat_path}")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"[CATALOG SALVO] {cat_path} com {len(catalog)} itens no total.")

    print("\n[SUCESSO COMPLETO] U.S. School of Music Letter #38 ingerida com sucesso!")

if __name__ == "__main__":
    main()
