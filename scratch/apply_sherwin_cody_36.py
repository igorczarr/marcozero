import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de Sherwin Cody School of English Letter #36...")
    
    with open('scratch/sherwin_cody_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    m1_idx = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO TRADUZIDA')
    m2_idx = raw_text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
    m3_idx = raw_text.find('MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO')

    if m2_idx == -1 or m3_idx == -1:
        print("[ERRO] Não foi possível localizar os marcadores dos módulos no texto!")
        sys.exit(1)

    body_text = raw_text[:m2_idx].strip()
    study_text = raw_text[m2_idx:m3_idx].strip()
    practical_text = raw_text[m3_idx:].strip()

    print(f"Body text (Carta/Anúncio): {len(body_text)} caracteres")
    print(f"Study text (Debriefing): {len(study_text)} caracteres")
    print(f"Practical text (Implementação): {len(practical_text)} caracteres")

    # Derivative slices
    s20_idx = raw_text.find('20. Cinco variações de gancho')
    s21_idx = raw_text.find('21. Linhas argumentativas para construir campanhas')
    s22_idx = raw_text.find('22. Linha editorial executável')
    s23_idx = raw_text.find('23. Arquitetura da oferta')
    s26_idx = raw_text.find('26. Template completo de anúncio')
    s27_idx = raw_text.find('27. Template completo de carrossel — 10 slides')
    s28_idx = raw_text.find('28. Exemplo preenchido — consultoria de posicionamento de marca')
    s29_idx = raw_text.find('29. Como testar a campanha')

    ganchos_body = raw_text[s20_idx:s21_idx].strip()
    editorial_body = raw_text[s22_idx:s23_idx].strip()
    oferta_body = raw_text[s23_idx:s26_idx].strip()

    # Template anuncio + exemplo preenchido anuncio
    anuncio_template = raw_text[s26_idx:s27_idx].strip()
    exemplo_bloco = raw_text[s28_idx:s29_idx].strip()
    ex_carrossel_idx = exemplo_bloco.find('Carrossel demonstrativo')
    if ex_carrossel_idx != -1:
        anuncio_exemplo = exemplo_bloco[:ex_carrossel_idx].strip()
        carrossel_exemplo = exemplo_bloco[ex_carrossel_idx:].strip()
    else:
        anuncio_exemplo = ""
        carrossel_exemplo = ""

    anuncio_body = anuncio_template + "\n\n---\n\n### Exemplo Prático Aplicado (Consultoria B2B)\n\n" + anuncio_exemplo
    carrossel_template = raw_text[s27_idx:s28_idx].strip()
    carrossel_body = carrossel_template + "\n\n---\n\n### Exemplo Prático Aplicado (Consultoria B2B)\n\n" + carrossel_exemplo

    key_takeaways = [
        "Headline de Autodiagnóstico em Pergunta ('Você comete estes erros em inglês?'): Transforma uma deficiência possível em curiosidade pessoal imediata, deslocando o foco da marca para a autoavaliação do leitor.",
        "Diagnóstico Causal antes da Solução: Explica por que o erro acontece (falta de formação de hábito e práticas convencionais inadequadas) antes de apresentar a solução, tornando o mecanismo uma consequência lógica.",
        "Mecanismo Único Nomeado (100% Self-Correcting Device): Materializa uma metodologia pedagógica abstrata na figura de um mentor silencioso permanente ao lado do aluno, conferindo tangibilidade e diferenciação.",
        "Simplificação por Números e Taxonomia Concreta: Divide a complexidade em blocos gerenciáveis (69 palavras, 12 princípios de pontuação, 25 erros típicos), reduzindo a intimidação percebida.",
        "Redução da Barreira de Esforço ('Apenas 15 Minutos por Dia'): Promete progresso em pequenas frações de tempo extraídas de rotinas já existentes, neutralizando a objeção de falta de tempo.",
        "Lead Magnet de Baixo Compromisso: Oferece um livro gratuito e fascinante sem obrigação comercial, garantindo explicitamente que 'nenhum representante fará uma visita' para eliminar a fricção inicial.",
        "Subtítulos como Segunda Camada de Venda: Os intertítulos contam toda a história persuasiva de ponta a ponta, permitindo que o leitor dinâmico absorva o argumento essencial mesmo apenas escaneando a página.",
        "Ética Contemporânea e Superação do Elitismo: Preserva a força diagnóstica e a busca por clareza e desenvoltura, eliminando qualquer recurso a vergonha social ou preconceito linguístico."
    ]

    actionable_steps = [
        "1. Iniciar a comunicação com uma pergunta de autodiagnóstico que aponte falhas recorrentes e específicas do público-alvo.",
        "2. Ilustrar o problema com exemplos concretos e reconhecíveis, evitando abstrações ou críticas genéricas.",
        "3. Identificar a causa-raiz do problema antes de ofertar a solução, mostrando por que as abordagens comuns falham em resolver essa causa.",
        "4. Batizar o método com um mecanismo único e intuitivo, utilizando metáforas visuais (como o mentor ao lado) para torná-lo memorável.",
        "5. Simplificar o universo de aprendizado ou execução por meio de taxonomias numéricas claras (ex: os 5 erros críticos, os 3 pilares essenciais).",
        "6. Dimensionar uma rotina mínima viável diária (ex: 15 minutos) que caiba em tempos mortos do cotidiano do cliente.",
        "7. Criar uma oferta de entrada gratuita (guia, diagnóstico ou aula) de alto valor prático para estabelecer o primeiro compromisso sem atrito.",
        "8. Blindar o convite inicial com a remoção explícita de objeções (sem pressão de vendedor, sem obrigação de compra).",
        "9. Estruturar os subtítulos editoriais para que conduzam o leitor autonomamente por todo o raciocínio persuasivo."
    ]

    framework_breakdown = {
        "fase_1_diagnostico_e_causa": {
            "nome": "Headline Interrogativa e Diagnóstico Causal",
            "elementos": [
                "Headline 'Você comete estes erros?'",
                "Exemplos práticos de pronúncia, ortografia e pontuação",
                "Diagnóstico: a falta de formação de hábitos",
                "O contraste com os métodos escolares convencionais"
            ]
        },
        "fase_2_mecanismo_e_prova": {
            "nome": "Mecanismo Autocorretivo, Provas e Facilidade",
            "elementos": [
                "O 100% Self-Correcting Device (mentor ao lado)",
                "O experimento científico no Sistema de Gary",
                "Simplificação: 69 palavras e 25 erros típicos",
                "Rotina de 15 minutos ao dia",
                "Depoimentos por benefício múltiplo"
            ]
        },
        "fase_3_oferta_de_entrada_e_cupom": {
            "nome": "Lead Magnet Gratuito e Remoção de Fricção",
            "elementos": [
                "Livro gratuito explicativo",
                "Cupom destacável sem compromisso",
                "Remoção de objeção: nenhum vendedor fará visita",
                "Opção de livretos escolares específicos"
            ]
        }
    }

    target_niches = [
        "Escolas de Idiomas, Cursos Preparatórios e Formação em Comunicação",
        "Consultorias de Posicionamento de Marca, Branding e Design Estratégico",
        "Mentorias Executivas, Treinamentos Corporativos e Desenvolvimento de Liderança",
        "Serviços Profissionais B2B, Contabilidade, Advocacia e Consultoria Financeira",
        "Plataformas EdTech, Cursos Online e Formações Técnicas com Metodologia Prática"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. DATABASE UPDATES
    with engine.begin() as conn:
        # Check current item 3418
        res = conn.execute(text("SELECT id, title, metadata_json FROM library_items WHERE id = 3418")).fetchone()
        if not res:
            print("[ERRO] Item 3418 não existe no banco!")
            sys.exit(1)

        meta_3418 = dict(res[2] or {})
        meta_3418.update({
            "author": "Sherwin Cody / Maxwell Sackheim / AWAI Hall of Fame",
            "source_file": "24. smpl_HoF_cw_36.pdf",
            "letter_number": 36,
            "total_pages": 1,
            "has_transcription": True,
            "transcription_status": "completed",
            "has_commented_study": True,
            "study_summary": "Estudo aprofundado do anúncio de resposta direta mais longevo da história: headline de autodiagnóstico, mecanismo 100% autocorretivo, rotina de 15 minutos, lead magnet sem atrito, desconstrução dos 7 pilares editoriais e templates executáveis.",
            "last_transcribed_at": now_iso
        })

        tags_3418 = ["Sherwin Cody", "Maxwell Sackheim", "AWAI Hall of Fame", "Educação", "Lead Magnet", "Autodiagnóstico", "Mecanismo Único", "Space Ad"]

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
                WHERE id = 3418
            """),
            {
                "title": "Sherwin Cody: Você Comete Estes Erros em Inglês? (AWAI #36)",
                "author": "Sherwin Cody / Maxwell Sackheim / AWAI Hall of Fame",
                "description": "Anúncio clássico de página inteira que ficou no ar por 40 anos: headline interrogativa de autodiagnóstico, mecanismo 100% autocorretivo, rotina de 15 minutos e livro gratuito como lead magnet.",
                "body": body_text,
                "tags": json.dumps(tags_3418, ensure_ascii=False),
                "meta": json.dumps(meta_3418, ensure_ascii=False)
            }
        )
        print("[DB OK] Item 3418 atualizado.")

        # Update or Insert study
        study_meta = {
            "letter_number": 36,
            "source": "AWAI Direct Mail Hall of Fame",
            "original_file": "24. smpl_HoF_cw_36.pdf",
            "author": "Sherwin Cody / Maxwell Sackheim",
            "pages": 1,
            "letter_char_count": len(body_text),
            "study_char_count": len(study_text),
            "practical_char_count": len(practical_text),
            "updated_at": now_iso
        }

        study_exists = conn.execute(text("SELECT id FROM library_item_studies WHERE library_item_id = 3418")).fetchone()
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
                    WHERE library_item_id = 3418
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Sherwin Cody School of English Letter #36",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Estudo existente atualizado para item 3418.")
        else:
            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown, target_niches,
                        metadata_json, created_at, updated_at
                    ) VALUES (
                        3418, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown, :target_niches,
                        :metadata_json, NOW(), NOW()
                    )
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Sherwin Cody School of English Letter #36",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Novo estudo inserido para item 3418.")

        # Derivatives definition
        derivatives = [
            {
                "id": 3680,
                "title": "Gancho: Autodiagnóstico & Erros Invisíveis — [Sherwin Cody]",
                "category": "Ganchos",
                "item_type": "hook",
                "description": "5 variações de abertura de alto impacto (Autodiagnóstico, Erro Recorrente, Custo Invisível, Prática Direcionada, Método de Correção) extraídos da Sherwin Cody Letter #36.",
                "tags": ["Sherwin Cody", "Ganchos", "Implementação Prática"],
                "body_text": ganchos_body,
                "metadata_json": {
                    "source_file": "24. smpl_HoF_cw_36.pdf",
                    "parent_item_id": 3418,
                    "framework": "Diagnóstico de Erros + Ciclo de Correção",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3681,
                "title": "Carrossel: Você Está Cometendo Estes Erros Sem Perceber? (10 Lâminas)",
                "category": "Carrosséis",
                "item_type": "carousel",
                "description": "Roteiro completo de carrossel em 10 lâminas (Autodiagnóstico, Causa, Quebra de Crença, Mecanismo e Lead Magnet) com exemplo aplicado para posicionamento.",
                "tags": ["Sherwin Cody", "Carrosséis", "Implementação Prática"],
                "body_text": carrossel_body,
                "metadata_json": {
                    "source_file": "24. smpl_HoF_cw_36.pdf",
                    "parent_item_id": 3418,
                    "framework": "Diagnóstico de Erros + Ciclo de Correção",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3682,
                "title": "Anúncio: Diagnóstico, Mecanismo e Material Gratuito — Meta Ads",
                "category": "Anúncios",
                "item_type": "ad",
                "description": "Template completo de anúncio direto para Meta Ads com headline interrogativa de autodiagnóstico, mecanismo autocorretivo e lead magnet gratuito.",
                "tags": ["Sherwin Cody", "Anúncios", "Implementação Prática"],
                "body_text": anuncio_body,
                "metadata_json": {
                    "source_file": "24. smpl_HoF_cw_36.pdf",
                    "parent_item_id": 3418,
                    "framework": "Diagnóstico de Erros + Ciclo de Correção",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3683,
                "title": "Oferta: Lead Magnet de Baixo Compromisso & Reversão de Risco (Mecanismo Sherwin Cody)",
                "category": "Oferta",
                "item_type": "letter",
                "description": "Arquitetura completa de oferta de entrada, lead magnet gratuito sem obrigação, especificação técnica e matriz de redução de risco extraída da Carta #36.",
                "tags": ["Sherwin Cody", "Oferta", "Implementação Prática"],
                "body_text": oferta_body,
                "metadata_json": {
                    "source_file": "24. smpl_HoF_cw_36.pdf",
                    "parent_item_id": 3418,
                    "framework": "Diagnóstico de Erros + Ciclo de Correção",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3684,
                "title": "Linha Editorial: Da Insegurança à Autonomia em 7 Pilares (Sherwin Cody)",
                "category": "Linha Editorial",
                "item_type": "script",
                "description": "Estratégia de conteúdo completa em 7 pilares editoriais com distribuição percentual, formatos, CTAs e diretrizes éticas baseada na campanha de Sherwin Cody.",
                "tags": ["Sherwin Cody", "Linha Editorial", "Implementação Prática"],
                "body_text": editorial_body,
                "metadata_json": {
                    "source_file": "24. smpl_HoF_cw_36.pdf",
                    "parent_item_id": 3418,
                    "framework": "Diagnóstico de Erros + Ciclo de Correção",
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

        # Update primary item at index 14 or matching cw_36
        updated_primary = False
        for idx, entry in enumerate(catalog):
            source = str(entry.get("source_file", "")).lower()
            title = str(entry.get("title", "")).lower()
            eid = entry.get("id")

            if "cw_36" in source or "carta #36" in title or "sherwin cody" in title or eid == 3418:
                entry["id"] = 3418
                entry["title"] = "Sherwin Cody: Você Comete Estes Erros em Inglês? (AWAI #36)"
                entry["author"] = "Sherwin Cody / Maxwell Sackheim / AWAI Hall of Fame"
                entry["description"] = "Anúncio clássico de página inteira que ficou no ar por 40 anos: headline interrogativa de autodiagnóstico, mecanismo 100% autocorretivo, rotina de 15 minutos e livro gratuito como lead magnet."
                entry["full_text"] = body_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_text
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 36,
                    "pages": 1,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(body_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_text),
                    "updated_at": now_iso
                }
                print(f"[CATALOG OK] Item principal 3418 atualizado no índice {idx} de {cat_path}")
                updated_primary = True
                break

        if not updated_primary:
            print(f"[ERRO] Não encontrou item principal para Sherwin Cody em {cat_path}")

        # Update or append derivatives
        existing_ids = {item.get("id"): idx for idx, item in enumerate(catalog) if item.get("id") is not None}

        for d in derivatives:
            entry_data = {
                "id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "type": d["item_type"],
                "author": "Sherwin Cody / Maxwell Sackheim",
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

    print("\n[SUCESSO COMPLETO] Sherwin Cody School of English Letter #36 ingerida com sucesso!")

if __name__ == "__main__":
    main()
