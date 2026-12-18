"""
PRISMA 2.1 · Etapa 1: Testes determinísticos do Research Data Plane.
Valida:
1. Classificação dos 13 registros da auditoria (4 tiers + 7 categorias B2B).
2. Preservação de DATA_GOVERNANCE_MATRIX (len == 9) + SOURCE_PERMISSION_REGISTRY + quarentena legal do Reddit.
3. GooglePlayReviewsCollector(b2b_only=True) filtrando homônimos B2C (Asana Rebel, Bling Bate-papo, PicPay).
4. Deduplicação em 2 estágios (exata + TF-IDF cosseno >= 0.92).
5. Estratificação de Parquet sintético garantindo zero excluded/quarantine/reddit e teto <= 50% por plataforma.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import pandas as pd

from modules.prisma_engine.collectors.app_reviews import GooglePlayReviewsCollector
from modules.prisma_engine.collectors.sources import (
    DATA_GOVERNANCE_MATRIX,
    SOURCE_PERMISSION_REGISTRY,
    is_source_allowed_for_report,
)
from modules.prisma_engine.corpus_auditor import (
    B2B_CATEGORIES,
    audit_and_stratify_silver_corpus,
    classify_app_relevance,
    classify_corpus_record,
    deduplicate_records,
)


def test_audit_13_benchmark_apps_and_seven_b2b_categories():
    assert len(B2B_CATEGORIES) == 7

    excluded_cases = [
        ("com.picpay", "Banco PicPay: Cartão, Pix e +", "FINANCE"),
        ("com.asanayoga.asanarebel", "Asana Rebel: Yoga e Fitness", "HEALTH_AND_FITNESS"),
        ("com.live.bling.android", "Bling - Bate-papo por vídeo", "SOCIAL"),
        ("br.com.uol.ps.myaccount", "Banco PagBank: Conta, Tap On +", "FINANCE"),
    ]
    for aid, title, genre in excluded_cases:
        res = classify_app_relevance(app_id=aid, title=title, genre_id=genre)
        assert res["relevance_tier"] == "excluded", (aid, res)

    quarantine_ml = classify_app_relevance(app_id="com.mercadolibre", title="Mercado Livre: Presentes Natal")
    assert quarantine_ml["relevance_tier"] == "quarantine"

    adjacent_cases = [
        ("com.whatsapp.w4b", "WhatsApp Business"),
        ("com.mercadopago.wallet", "Mercado Pago: Conta Digital"),
        ("com.google.android.apps.docs.editors.sheets", "Google Planilhas"),
        ("com.microsoft.office.excel", "Microsoft Excel: Spreadsheets"),
        ("com.trello", "Trello: organize o que quiser!"),
    ]
    for aid, title in adjacent_cases:
        res = classify_app_relevance(app_id=aid, title=title)
        assert res["relevance_tier"] == "adjacent_benchmark", (aid, res)

    core_cases = [
        ("com.organisyssoftware.bling", "Bling!", "erp_gestao_empresarial"),
        ("br.com.agendor", "Agendor - CRM para Vendas", "crm_gestao_comercial"),
        ("com.pipedrive", "Pipedrive – CRM de Vendas", "crm_gestao_comercial"),
        ("br.com.omie", "Omie", "erp_gestao_empresarial"),
        ("com.contaazul.mobile.pro.ca_mobile_pro", "Conta Azul de Bolso", "gestao_financeira_pme"),
        ("br.com.uol.ps.pagvendas.gp", "PagVendas: Tap, Vendas, Gestão", "gestao_financeira_pme"),
        ("com.asana.app", "Asana: gestão de trabalho", "tarefas_projetos"),
    ]
    for aid, title, expected_cat in core_cases:
        res = classify_app_relevance(app_id=aid, title=title)
        assert res["relevance_tier"] == "core_b2b", (aid, res)
        assert res["b2b_category"] == expected_cat


def test_source_permission_registry_and_reddit_quarantine():
    assert len(DATA_GOVERNANCE_MATRIX) == 9
    for _plat, perms in SOURCE_PERMISSION_REGISTRY.items():
        assert {"collect", "commercial_use", "report_inclusion", "model_training", "legal_status"}.issubset(perms.keys())

    ok_strict, reason_strict = is_source_allowed_for_report("reddit", strict_commercial=True)
    assert ok_strict is False
    assert "quarantined_legal" in reason_strict

    ok_perm, reason_perm = is_source_allowed_for_report("reddit", strict_commercial=False)
    assert ok_perm is True
    assert reason_perm == "research_permissive_override"

    ok_gp, _ = is_source_allowed_for_report("google_play", strict_commercial=True)
    assert ok_gp is True

    rec_reddit = classify_corpus_record(
        {"platform": "reddit", "text": "Planilha no financeiro atrasa fechamento mensal da empresa.", "source_url": "https://reddit.com/r/1", "lang": "pt"},
        strict_commercial=True,
    )
    assert rec_reddit["relevance_tier"] == "quarantine"
    assert rec_reddit["legal_status"] == "quarantined_legal"
    assert rec_reddit["eligible_for_primary"] is False


def test_google_play_collector_filters_b2c_homonyms(tmp_path: Path):
    def fake_search(q: str, **kw):
        return [
            {"appId": "com.asanayoga.asanarebel", "title": "Asana Rebel: Yoga e Fitness", "genreId": "HEALTH_AND_FITNESS"},
            {"appId": "com.live.bling.android", "title": "Bling - Bate-papo por vídeo", "genreId": "SOCIAL"},
            {"appId": "com.picpay", "title": "Banco PicPay: Cartão, Pix", "genreId": "FINANCE"},
            {"appId": "com.asana.app", "title": "Asana: gestão de trabalho", "genreId": "PRODUCTIVITY"},
            {"appId": "com.organisyssoftware.bling", "title": "Bling!", "genreId": "BUSINESS"},
        ]

    def fake_reviews(app_id: str, **kw):
        sf = kw.get("filter_score_with") or 2
        return (
            [
                {
                    "content": f"Avaliação real B2B de {app_id}: dificulta controlar tarefas e pedidos da equipe comercial.",
                    "score": sf,
                    "thumbsUpCount": 11,
                    "userName": "Gestor",
                    "at": "2026-11-10 12:00:00",
                }
            ],
            None,
        )

    col = GooglePlayReviewsCollector(search_fn=fake_search, reviews_fn=fake_reviews, max_apps_per_query=2, b2b_only=True, cache_dir=tmp_path / "gp")
    res = col.collect(["Asana Bling"], limit_per_query=20, use_cache=False)
    assert res.status == "ok"
    app_ids = {s.meta.get("app_id") for s in res.signals}
    assert app_ids == {"com.asana.app", "com.organisyssoftware.bling"}
    assert all(s.meta.get("relevance_tier") == "core_b2b" for s in res.signals)
    assert all(s.meta.get("voc_plane_hint") in {"insatisfacao", "pos_compra", "experiencia"} for s in res.signals)


def test_deduplicate_records_exact_and_near_duplicate():
    records = [
        {"platform": "google_play", "text": "Sistema trava na emissão de nota fiscal e suporte demora para responder.", "engagement": 50},
        {"platform": "google_play", "text": "Sistema trava na emissao de nota fiscal e suporte demora para responder.", "engagement": 10},
        {"platform": "google_play", "text": "Sistema trava na emissão de nota fiscal e o suporte demora muito para responder.", "engagement": 15},
        {"platform": "google_play", "text": "Relatórios financeiros e controle de estoque funcionam bem no ERP.", "engagement": 30},
    ]
    kept, removed = deduplicate_records(records, cosine_threshold=0.80)
    assert removed == 2
    assert len(kept) == 2
    assert kept[0]["engagement"] == 50


def test_audit_and_stratify_silver_corpus_enforces_gates(tmp_path: Path):
    rows = []
    # 60 google_play B2C excluded (PicPay) com altíssimo engajamento
    for i in range(60):
        rows.append({
            "platform": "google_play",
            "territory": "experiencias",
            "source_url": "https://play.google.com/store/apps/details?id=com.picpay",
            "source_title": "Google Play · Banco PicPay (1★)",
            "query": "PagBank",
            "text": f"Péssimo atendimento no Pix do banco PicPay caso único número {i} com atraso na conta.",
            "lang": "pt",
            "engagement": 9000 + i,
            "evidence_type": "objecao",
        })
    # 30 google_play adjacent (Trello)
    for i in range(30):
        rows.append({
            "platform": "google_play",
            "territory": "experiencias",
            "source_url": "https://play.google.com/store/apps/details?id=com.trello",
            "source_title": "Google Play · Trello: organize o que quiser! (3★)",
            "query": "Trello",
            "text": f"Uso Trello para organizar tarefas pessoais mas sinto falta de relatórios operacionais {i}.",
            "lang": "pt",
            "engagement": 400 + i,
            "evidence_type": "dor",
        })
    # 15 reddit (quarentena legal)
    for i in range(15):
        rows.append({
            "platform": "reddit",
            "territory": "voz_consumidor",
            "source_url": f"https://reddit.com/r/empreendedorismo/{i}",
            "source_title": "Reddit r/empreendedorismo",
            "query": "CRM PME",
            "text": f"Na minha empresa trocar planilha por CRM exige treinamento da equipe comercial {i}.",
            "lang": "pt",
            "engagement": 300 + i,
            "evidence_type": "dor",
        })
    # 40 google_play core_b2b (Omie e Agendor)
    for i in range(40):
        aid = "br.com.omie" if i % 2 == 0 else "br.com.agendor"
        title = "Omie" if i % 2 == 0 else "Agendor - CRM para Vendas"
        rows.append({
            "platform": "google_play",
            "territory": "experiencias",
            "source_url": f"https://play.google.com/store/apps/details?id={aid}",
            "source_title": f"Google Play · {title} (2★)",
            "query": title,
            "text": f"Implantação do {title} na pequena empresa exigiu suporte especializado no módulo {i}.",
            "lang": "pt",
            "engagement": 200 + i,
            "evidence_type": "objecao",
        })
    # 20 youtube + reclame_aqui PT-BR elegíveis
    for i in range(12):
        rows.append({
            "platform": "youtube",
            "territory": "voz_consumidor",
            "source_url": f"https://youtube.com/watch?v=vid{i}",
            "source_title": "Gestão de PME sem planilha",
            "query": "organizar empresa",
            "text": f"Minha equipe comercial perde histórico de clientes no WhatsApp todo dia no caso {i}.",
            "lang": "pt",
            "engagement": 100 + i,
            "evidence_type": "dor",
        })
    for i in range(8):
        rows.append({
            "platform": "reclame_aqui",
            "territory": "experiencias",
            "source_url": f"https://reclameaqui.com.br/empresa/caso-{i}",
            "source_title": "Reclame Aqui ERP",
            "query": "ERP suporte",
            "text": f"Contratei implantação de sistema de gestão e não recebi acompanhamento técnico {i}.",
            "lang": "pt",
            "engagement": 150 + i,
            "evidence_type": "objecao",
        })

    pq_path = tmp_path / "signals.parquet"
    pd.DataFrame(rows).to_parquet(pq_path, index=False)

    res = audit_and_stratify_silver_corpus(pq_path, strict_commercial=True, target_sample_size=80, max_platform_share=0.50)
    m = res["manifest"]
    sel = res["eligible_sample"]
    adj = res["adjacent_benchmark_sample"]

    assert m["total_raw_records"] == 165
    assert m["excluded_in_selected_sample"] == 0
    assert m["quarantined_in_selected_sample"] == 0
    assert m["selected_max_platform_share"] <= 0.50
    plats = Counter(r["platform"] for r in sel)
    assert "reddit" not in plats
    assert all(r["relevance_tier"] == "core_b2b" for r in sel)
    assert len(adj) > 0
    assert all(r["relevance_tier"] == "adjacent_benchmark" for r in adj)


def test_excludes_reclame_aqui_boilerplate_and_amazon_off_topic():
    ra_faq = classify_corpus_record({
        "platform": "reclame_aqui",
        "source_title": "Lista de reclamações: Bling - Como entrar em contato",
        "source_url": "https://www.reclameaqui.com.br/empresa/bling/lista-reclamacoes/",
        "text": "Veja a reputação da empresa no Reclame Aqui e dúvidas frequentes de atendimento.",
        "lang": "pt",
    })
    assert ra_faq["relevance_tier"] == "excluded"
    assert ra_faq["eligible_for_primary"] is False
    assert ra_faq["audit_reason"] == "boilerplate_faq_or_off_topic"

    amz_drop = classify_corpus_record({
        "platform": "amazon",
        "source_title": "Dropshipping Nacional na Prática",
        "source_url": "https://www.amazon.com.br/dp/B09EXAMPLE",
        "text": "Guia para vender na Amazon e montar loja de dropshipping sem estoque.",
        "lang": "pt",
    })
    assert amz_drop["relevance_tier"] == "excluded"
    assert amz_drop["eligible_for_primary"] is False
    assert amz_drop["audit_reason"] == "boilerplate_faq_or_off_topic"


def test_excludes_residual_ibge_geodesia_amazon_offtopic_ra_udemy_and_personal_yt():
    ibge_geo = classify_corpus_record({
        "platform": "ibge",
        "source_title": "IBGE lança novas funcionalidades da Rede Maregráfica Permanente para Geodésia",
        "source_url": "https://agenciadenoticias.ibge.gov.br/agencia-noticias/1",
        "text": "Dados sobre variação do nível do mar e geodésia no território nacional.",
        "lang": "pt",
    })
    assert ibge_geo["relevance_tier"] == "excluded"
    assert ibge_geo["audit_reason"] == "ibge_sebrae_off_topic"

    amz_anti = classify_corpus_record({
        "platform": "amazon",
        "source_title": "Gestão antiwoke: Como construir empresas bilionárias",
        "source_url": "https://www.amazon.com.br/dp/B09ANTI",
        "text": "Em Gestão Antiwoke reúne duas décadas para defender tese corporativa.",
        "lang": "pt",
    })
    assert amz_anti["relevance_tier"] == "excluded"

    ra_bio = classify_corpus_record({
        "platform": "reclame_aqui",
        "source_title": "Conta Azul - Institucional",
        "source_url": "https://www.reclameaqui.com.br/empresa/conta-azul/",
        "text": "A Conta Azul é a empresa brasileira que está transformando o Brasil por meio do empreendedorismo.",
        "lang": "pt",
    })
    assert ra_bio["relevance_tier"] == "excluded"
    assert ra_bio["audit_reason"] == "boilerplate_faq_or_off_topic"

    yt_personal = classify_corpus_record({
        "platform": "youtube",
        "source_title": "Planilha financeira pessoal",
        "source_url": "https://youtube.com/watch?v=pers1",
        "text": "Eu faço isso há 3 anos e até pq a gente não gasta dinheiro o dia todo com salário.",
        "lang": "pt",
    })
    assert yt_personal["relevance_tier"] == "excluded"
    assert yt_personal["audit_reason"] == "consumer_noise_match"
