"""Testes automatizados do Motor Raio-X Real (PRISMA + Scraping Ético + Editor Auditado + Estúdio 50/50)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from database.connection import SessionLocal, init_db
from modules.prisma_engine.collectors.base import CollectorResult, RawSignal
from modules.prisma_engine.collectors.client_instagram_apify import (
    capture_client_instagram,
    normalize_instagram_username,
)
from modules.prisma_engine.collectors.meta_ads_apify import capture_meta_ad_library
from modules.prisma_engine.collectors.public_fetch import FetchResult
from modules.prisma_engine.collectors.seo_serp_collector import collect_seo_and_serp
from modules.exports.xray_editorial_html import build_xray_editorial_html
from modules.exports.xray_pdf_generator import render_xray_pdf_bytes
from modules.prisma_engine.xray_deep_analyzer import run_deep_analysis
from modules.prisma_engine.xray_editor import synthesize_executive_dossier, validate_editor_output
from modules.prisma_engine.xray_engine import is_portuguese_signal, run_real_xray
from modules.prisma_engine.xray_prompts import (
    build_pillar1_persona_prompt,
    build_pillar2_market_prompt,
    build_pillar3_branding_prompt,
)
from modules.studio.xray_studio_sample import build_studio_sample
from routers.market_xray import MarketXRayRequest, generate_market_xray, list_popular_segments


class _MockCollector:
    def __init__(self, source: str, signals: List[RawSignal]):
        self.source = source
        self._signals = signals

    def collect(self, queries, limit_per_query=6, use_cache=True, context=None):
        return CollectorResult(
            source=self.source,
            status="ok" if self._signals else "degraded",
            signals=list(self._signals),
            queries_attempted=len(queries),
            queries_succeeded=len(queries) if self._signals else 0,
            coverage=1.0 if self._signals else 0.0,
            latency_ms=12,
        )


class _MockFetcher:
    def fetch(self, url: str) -> FetchResult:
        if "reddit.com" in url:
            return FetchResult(url, "robots_disallowed", reason="robots.txt nao permite")
        if "reclameaqui.com" in url:
            return FetchResult(url, "blocked", reason="http_403", http_status=403)
        if "clinicaaurora.com.br" in url:
            return FetchResult(
                url,
                "ok",
                title="Clínica Aurora Curitiba",
                text="Planejamento digital 3D antes de qualquer desgaste dentário com teste físico em boca.",
                http_status=200,
            )
        return FetchResult(
            url,
            "ok",
            title="Relato público",
            text="Tenho medo de desgastar dente saudável para colocar lente de resina e ficar artificial.",
            http_status=200,
        )


def test_xray_real_engine_separates_voc_and_preserves_identity_slots(tmp_path):
    init_db()
    db = SessionLocal()
    try:
        cols = {
            "google_autocomplete": _MockCollector(
                "google_autocomplete",
                [
                    RawSignal("google_autocomplete", "demanda", "https://suggestqueries.google.com", "Suggest", "odonto", "lente de contato dental desgasta o dente", engagement=25),
                    RawSignal("google_autocomplete", "demanda", "https://suggestqueries.google.com", "Suggest", "odonto", "faceta em resina fica artificial com o tempo", engagement=22),
                ],
            ),
            "reddit": _MockCollector(
                "reddit",
                [
                    RawSignal("reddit", "voz_consumidor", "https://www.reddit.com/r/brasil/1", "Reddit", "odonto", "Fiz orçamento e cada dentista falou um preço sem mostrar exame nem simulação.", engagement=30),
                ],
            ),
            "reclame_aqui": _MockCollector(
                "reclame_aqui",
                [
                    RawSignal("reclame_aqui", "experiencias", "https://www.reclameaqui.com.br/clinica/1", "Reclame Aqui", "odonto", "Prometeram entrega em 3 dias e depois cobraram ajuste escondido sem suporte.", engagement=40),
                    RawSignal("reclame_aqui", "experiencias", "https://www.reclameaqui.com.br/lista-reclamacoes", "Lista", "odonto", "Lista de reclamações: Quer saber os principais motivos de reclamações recebidas?", engagement=10),
                ],
            ),
            "x": _MockCollector(
                "x",
                [
                    RawSignal("x", "voz_consumidor", "https://x.com/user/status/1", "X", "odonto", "Pavor de ficar com dente de teclado branco opaco igual todo mundo no Instagram.", engagement=28),
                ],
            ),
            "google_business": _MockCollector(
                "google_business",
                [
                    RawSignal("google_business", "experiencias", "https://www.google.com/maps", "GMN", "odonto", "Estabelecimento 'Clínica Aurora' (Clínica odontológica) avaliado com nota 4.9/5 em 180 avaliações públicas.", engagement=35),
                ],
            ),
        }

        def _fake_places(_base, _city, _own):
            return [
                {
                    "name": "Clínica Aurora Curitiba",
                    "rating": 4.9,
                    "reviews": 180,
                    "category": "Clínica odontológica",
                    "website": "https://clinicaaurora.com.br",
                    "source": "Google Meu Negócio",
                }
            ]

        study = run_real_xray(
            db,
            segment="Odontologia Estética",
            business_name="Clínica Modelo",
            city="Curitiba",
            collectors=cols,
            fetcher=_MockFetcher(),
            places_fn=_fake_places,
        )
        assert study["subniche"]["slug"] == "odontologia_estetica_lentes_biomimetica"
        # Boilerplate de listagem do Reclame Aqui foi filtrado
        assert all("Lista de reclamações" not in e["excerpt"] for e in study["evidence"])
        # Telemetria registrou robots_disallowed e blocked sem burlar
        assert study["page_reading"]["reddit"]["robots"] == 1
        assert study["page_reading"]["reclame_aqui"]["blocked"] == 1
        # Scraping ético do site do concorrente local funcionou
        assert "Planejamento digital 3D" in study["local_competitors"][0]["observed_promise"]
        # Corpus VoC separado: termo "estabelecimento" não contaminou o léxico
        lex_terms = [x["term"] for x in (study["persona"].get("lexicon") or [])]
        assert not any("estabelecimento" in t for t in lex_terms)

        sample = build_studio_sample(study, "Clínica Modelo")
        assert sample["available"] is True
        assert isinstance(sample.get("raw_swipe_scenes"), list) and len(sample["raw_swipe_scenes"]) >= 3
        # Ao menos 1 bloco de identidade humana em aberto
        assert any(b["role"] == "identity_50" for b in sample["blocks"])
        assert "[SEU TOQUE AUTORAL" in sample["caption"]["body"]

        dossier = synthesize_executive_dossier(
            study, sample, business_name="Clínica Modelo", segment="Odontologia Estética", city="Curitiba"
        )
        assert len(dossier["top_audience_pains"]) == 3
        assert dossier["market_snapshot"]["local_competitors"][0]["name"] == "Clínica Aurora Curitiba"
        assert dossier["studio_sample"]["available"] is True
    finally:
        db.close()


def test_llm_validator_rejects_hallucinated_evidence_and_banned_terms():
    bad_code = {
        "positioning_opportunity": {"title": "Tese real", "summary": "Resumo.", "saturated_promises_to_avoid": ["a", "b", "c"]},
        "errc_action_plan": {"eliminar": "a", "reduzir": "b", "elevar": "c", "criar": "d"},
        "top_audience_pains": [
            {"rank": "1", "evidence_code": "E999", "pain": "p", "commercial_impact": "i"},
            {"rank": "2", "evidence_code": "E001", "pain": "p", "commercial_impact": "i"},
            {"rank": "3", "evidence_code": "E002", "pain": "p", "commercial_impact": "i"},
        ],
        "competitor_blindspot": {"title": "t", "summary": "s", "strategic_warning": "w"},
        "whatsapp_closing_playbook": {"cta_keyword": "OK", "opening_reply": "oi", "qualifying_question": "q", "risk_reversal_offer": "r"},
        "quick_win_72h": ["d1", "d2", "d3"],
    }
    ok, reason = validate_editor_output(bad_code, valid_codes={"E001", "E002"})
    assert ok is False and "evidence_code_alucinado" in reason

    banned_ai = dict(bad_code)
    banned_ai["top_audience_pains"] = [
        {"rank": "1", "evidence_code": "E001", "pain": "p", "commercial_impact": "i"},
        {"rank": "2", "evidence_code": "E001", "pain": "p", "commercial_impact": "i"},
        {"rank": "3", "evidence_code": "E002", "pain": "p", "commercial_impact": "i"},
    ]
    banned_ai["positioning_opportunity"] = {
        "title": "Vamos destravar o ecossistema",
        "summary": "Resumo.",
        "saturated_promises_to_avoid": ["a", "b", "c"],
    }
    ok2, reason2 = validate_editor_output(banned_ai, valid_codes={"E001", "E002"})
    assert ok2 is False and "termo_banido" in reason2


def test_segments_endpoint_and_xray_route_contract():
    init_db()
    segs = list_popular_segments()
    assert segs["total_macros"] == 16
    assert sum(len(m["subniches"]) for m in segs["segments"]) >= 145

    db = SessionLocal()
    try:
        res = generate_market_xray(
            MarketXRayRequest(
                segment="Odontologia Estética",
                macro_slug="odontologia",
                subniche_slug="odontologia_estetica_lentes_biomimetica",
                business_name="Clínica Teste",
                city_or_scope="Curitiba",
            ),
            db=db,
        )
        assert res["share_token"].startswith("rx_")
        diag = res["diagnostic"]
        assert diag["resolved_subniche"] == "odontologia_estetica_lentes_biomimetica"
        assert diag["studio_sample"]["available"] is True
        assert len(diag["top_audience_pains"]) == 3
    finally:
        db.close()


def test_portuguese_signal_filter_and_apify_instagram_capture():
    es_sig = RawSignal(
        "youtube",
        "voz_consumidor",
        "https://youtube.com/watch?v=1",
        "YT",
        "odonto",
        'Mi dentista me dijo "Tus dientes son naturales, reales y tienes una buena mordida"',
    )
    es_sig2 = RawSignal(
        "youtube",
        "voz_consumidor",
        "https://youtube.com/watch?v=1b",
        "YT",
        "odonto",
        "Gracias por ser un dentista honesto creo que son pocos ❤",
    )
    pt_sig = RawSignal(
        "youtube",
        "voz_consumidor",
        "https://youtube.com/watch?v=2",
        "YT",
        "odonto",
        "Coloquei lentes de contato dental e achei o resultado bem natural sem desgaste.",
    )
    assert is_portuguese_signal(es_sig) is False
    assert is_portuguese_signal(es_sig2) is False
    assert is_portuguese_signal(pt_sig) is True

    assert normalize_instagram_username("https://www.instagram.com/dralucianaamaral/?hl=pt") == "dralucianaamaral"
    assert normalize_instagram_username("@clinica.modelo") == "clinica.modelo"

    class _FakeActor:
        def call(self, run_input, timeout_secs=90):
            return {"defaultDatasetId": "ds1"}

    class _FakeDataset:
        items = [
            {
                "username": "clinica.modelo",
                "fullName": "Clínica Modelo",
                "biography": "Odontologia Estética em Curitiba",
                "followersCount": 10000,
                "followsCount": 420,
                "postsCount": 150,
                "latestPosts": [
                    {"shortCode": "abc", "type": "Video", "caption": "Bastidores 3D", "likesCount": 120, "commentsCount": 20},
                    {"shortCode": "def", "type": "Sidecar", "caption": "Antes e depois", "likesCount": 80, "commentsCount": 20},
                ],
            }
        ]

        def list_items(self):
            return self

    class _FakeApify:
        def actor(self, _aid):
            return _FakeActor()

        def dataset(self, _ds):
            return _FakeDataset()

    ig = capture_client_instagram("@clinica.modelo", apify_client_factory=lambda _t: _FakeApify())
    assert ig["captured"] is True
    assert ig["followers_count"] == 10000
    assert ig["avg_likes"] == 100.0
    assert ig["avg_comments"] == 20.0
    assert ig["engagement_rate_pct"] == 1.2
    assert ig["post_types_breakdown"] == {"Video": 1, "Sidecar": 1}


def test_seo_serp_and_meta_ads_library_collectors(tmp_path):
    class _FakeFetcher:
        def fetch(self, url: str) -> FetchResult:
            return FetchResult(
                url,
                "ok",
                title="Lentes em Porcelana Curitiba",
                text="Planejamento digital 3D e agendamento via WhatsApp sem desgaste excessivo.",
                h1="Lentes de Contato Dental em Curitiba",
                h2s=["Como funciona o planejamento 3D", "Quanto dura a porcelana"],
            )

    def _fake_serper(_q: str, _num: int) -> Dict[str, Any]:
        return {
            "organic": [
                {"position": 1, "title": "Lentes Curitiba", "link": "https://clinica1.com.br/lentes", "snippet": "Veja como funciona o protocolo sem desgaste excessivo."}
            ],
            "ads": [
                {"title": "Avaliação 3D Lentes", "description": "Simulação antes de fechar seu tratamento.", "link": "https://clinica2.com.br"}
            ],
            "peopleAlsoAsk": [
                {"question": "Quanto custa lente de contato dental em Curitiba?", "snippet": "Depende do número de dentes.", "link": "https://clinica1.com.br"}
            ],
            "relatedSearches": [{"query": "lente de contato dental preço"}],
        }

    seo_dossier, seo_sigs = collect_seo_and_serp(
        base="Odontologia Estética",
        aliases=["lente de contato dental"],
        city="Curitiba",
        fetcher=_FakeFetcher(),  # type: ignore[arg-type]
        serper_fn=_fake_serper,
        max_pages_to_read=2,
    )
    assert seo_dossier["total_organic_results"] >= 1
    assert seo_dossier["top_pages_analyzed"][0]["h1"] == "Lentes de Contato Dental em Curitiba"
    assert len(seo_dossier["google_ads_observed"]) >= 1
    assert len(seo_dossier["people_also_ask"]) >= 1
    assert any(s.platform == "google_seo" for s in seo_sigs)

    def _fake_apify(_urls, _count):
        return [
            {
                "pageName": "Clínica Sorriso 3D",
                "adArchiveID": "999888",
                "publisherPlatform": ["INSTAGRAM"],
                "snapshot": {
                    "body": {"text": "Você já viu sorriso artificial? Faça seu teste 3D antes de decidir. https://x.com/utm"},
                    "ctaText": "Enviar mensagem",
                    "linkUrl": "https://clinicasorriso3d.com.br",
                    "pageProfilePictureUrl": "https://cdn.example/avatar.jpg",
                    "videos": [{"videoHdUrl": "https://cdn.example/ad_hd.mp4", "videoPreviewImageUrl": "https://cdn.example/thumb.jpg"}],
                    "images": [{"originalImageUrl": "https://cdn.example/banner.jpg"}],
                },
            }
        ]

    meta_ads, ad_sigs = capture_meta_ad_library(
        ["Odontologia Estética"], cache_dir=tmp_path, use_cache=False, apify_post_fn=_fake_apify
    )
    assert meta_ads["captured"] is True
    assert meta_ads["total_ads"] == 1
    assert meta_ads["ads"][0]["page_name"] == "Clínica Sorriso 3D"
    assert "https://x.com" not in meta_ads["ads"][0]["ad_copy"]
    assert meta_ads["ads"][0]["media_type"] == "video"
    assert meta_ads["ads"][0]["video_urls"] == ["https://cdn.example/ad_hd.mp4"]
    assert meta_ads["ads"][0]["image_urls"] == ["https://cdn.example/banner.jpg"]
    assert meta_ads["ads"][0]["preview_image_url"] == "https://cdn.example/thumb.jpg"
    assert meta_ads["ads"][0]["page_profile_picture_url"] == "https://cdn.example/avatar.jpg"
    assert ad_sigs[0].platform == "meta_ads_library"


def test_deep_4_pillars_prompts_and_analyzer_preserves_human_slots():
    raw_corpus = {
        "elapsed_s": 12.4,
        "subniche": {
            "slug": "odontologia_estetica_lentes_biomimetica",
            "macro_slug": "odontologia",
            "name": "Odontologia Estética",
            "label": "Odontologia Estética",
            "macro": "Odontologia",
            "sophistication_stage": 5,
            "regulatory_body": "CFO",
            "price_bands": ["R$ 5.000–R$ 38.000"],
            "red_ocean": ["Sorriso perfeito sem compromisso"],
        },
        "evidence": [
            {"code": "E000", "platform": "meta_ads_library", "type": "anuncio", "excerpt": "Anúncio ativo (Clínica X): ATENÇÃO CURITIBA! Sorriso novo em 1 dia!"},
            {"code": "E001", "platform": "reclame_aqui", "type": "objecao", "excerpt": "Dente escureceu após lentes de resina."},
            {"code": "E002", "platform": "youtube", "type": "dor", "excerpt": "Tenho medo de desgastar dente saudável e ficar artificial."},
            {"code": "E003", "platform": "reddit", "type": "criterio", "excerpt": "Cada dentista passa um valor diferente sem mostrar simulação."},
        ],
        "client_instagram": {"captured": True, "username": "clinicakwan", "followers_count": 1949, "engagement_rate_pct": 0.38, "biography": "Odontologia"},
        "local_competitors": [{"name": "Dra Anna Júlia", "rating": 5.0, "reviews": 60, "observed_promise": "Lentes com naturalidade"}],
        "seo_dossier": {"top_domains": [{"domain": "colgate.com.br", "appearances": 2}], "top_pages_analyzed": [], "queries_run": ["odontologia"]},
        "meta_ads": {"captured": True, "total_ads": 1, "ads": [{"page_name": "Clínica X", "hook": "Cuidado com lentes!", "ad_copy": "Teste 3D"}]},
        "persona_ml": {"lexicon": [{"term": "lentes"}], "emotions": {"dominant_triad": ["ansiedade"]}, "voice_bank": []},
        "market_intel": {"absa": {}, "white_spaces": [{"code": "WS-01", "title": "Previsibilidade 3D", "blue_ocean_angle": "Teste físico antes"}]},
    }
    _, u1 = build_pillar1_persona_prompt(raw_corpus, "Clínica Kwan", "Curitiba")
    _, u2 = build_pillar2_market_prompt(raw_corpus, "Clínica Kwan", "Curitiba")
    _, u3 = build_pillar3_branding_prompt(raw_corpus, "Clínica Kwan", "Curitiba")
    assert "clinicakwan" in u1 and "E001" in u1
    assert "colgate.com.br" in u2 and "Cuidado com lentes!" in u2
    assert "Previsibilidade 3D" in u3

    studio_sample = {
        "available": True,
        "letter": {"title": "Biohio Research", "author": "AWAI"},
        "blocks": [
            {"tag": "00:00-00:05 · GANCHO", "role": "swipe_50", "content": "Gancho base", "evidence_code": "E002"},
            {"tag": "00:25-00:45 · PROVA", "role": "identity_50", "content": "[INSIRA SEU CASO REAL]", "evidence_code": ""},
        ],
        "caption": {"hook_line": "Hook", "body": "[SEU TOQUE AUTORAL: caso real]", "cta_line": "Comente CRITERIO"},
    }

    def _fake_llm(pillar: str, _s: str, _u: str):
        if pillar == "pillar1_persona":
            return {
                "client_profile_audit": {"headline": "Auditoria", "bio_diagnosis": "Bio", "engagement_reading": "0.38%", "content_pattern": "Mix", "immediate_fix": "Fix"},
                "buyer_anthropology": {"decision_profile": "Criterioso", "hidden_desire": "Naturalidade", "dominant_emotions": ["cautela"], "tribal_lexicon_insight": "lentes"},
                "deep_objections": [
                    {"rank": "1", "title": "Medo artificial", "evidence_codes": ["E002", "E999"], "verbatim_anchor": "medo de desgastar", "psychological_root": "Risco", "commercial_bleed": "Perda", "communication_antidote": "Mockup"},
                    {"rank": "2", "title": "Escurecimento", "evidence_codes": ["E001"], "verbatim_anchor": "escureceu", "psychological_root": "Qualidade", "commercial_bleed": "Soma", "communication_antidote": "Protocolo"},
                    {"rank": "3", "title": "Preço opaco", "evidence_codes": ["E003"], "verbatim_anchor": "valor diferente", "psychological_root": "Desconfiança", "commercial_bleed": "Desconto", "communication_antidote": "Etapas"},
                ],
                "decision_triggers": [],
            }
        if pillar == "pillar2_market":
            # Simula termo banido para forcar fallback limpo neste pilar
            return {"market_reality_thesis": "Vamos destravar tudo", "local_competition_map": [], "seo_and_search_intelligence": {}, "meta_ads_teardown": {}, "competitor_blindspot": {"title": "x"}}
        if pillar == "pillar3_branding":
            return {
                "positioning_opportunity": {"title": "Previsibilidade antes do preparo", "executive_argument": "Argumento sólido", "category_pov": "POV", "common_enemy": "Promoção", "saturated_promises_to_avoid": ["a"]},
                "proprietary_mechanism": {"name": "Protocolo Kwan", "tagline": "Teste antes", "how_it_works_3_steps": ["1", "2", "3"]},
                "errc_action_plan": {"eliminar": "a", "reduzir": "b", "elevar": "c", "criar": "d"},
            }
        return {
            "studio_editorial_rationale": "Estrutura clara",
            "reels_50_50_blocks": studio_sample["blocks"],
            "caption_blueprint": {"hook_line": "Hook real", "body": "Texto sem marcador", "cta_line": "Comente KWAN"},
            "whatsapp_closing_playbook": {"cta_keyword": "KWAN", "opening_reply": "Oi", "qualifying_question": "Q", "objection_handling_script": "O", "risk_reversal_offer": "R"},
            "quick_win_72h": ["d1", "d2", "d3"],
        }

    dossier = run_deep_analysis(raw_corpus, studio_sample, business_name="Clínica Kwan", segment="Odontologia Estética", city="Curitiba", llm_fn=_fake_llm)
    assert dossier["pillar_modes"]["pillar1"] == "gpt-4o"
    assert dossier["pillar_modes"]["pillar2"].startswith("fallback:")
    assert dossier["pillar1_persona"]["deep_objections"][0]["evidence_codes"] == ["E002"]
    assert "[SEU TOQUE AUTORAL" in dossier["pillar4_studio"]["caption_blueprint"]["body"]
    assert any(b["role"] == "identity_50" for b in dossier["pillar4_studio"]["reels_50_50_blocks"])
    # Garante que anuncios da Meta nao vazam em voice_quotes
    assert all(q.get("platform") != "meta_ads_library" for q in (dossier["persona_snapshot"].get("voice_quotes") or []))


def test_xray_editorial_html_sovereign_branding_and_svgs():
    payload = {
        "business_name": "Clínica <script>alert(1)</script> Kwan",
        "segment": "Odontologia Estética",
        "city_or_scope": "Curitiba",
        "source_telemetry": {
            "total_evidence_corpus": 976,
            "sources": [{"source": "youtube", "items": 50}, {"source": "google_seo_serp", "items": 48}],
        },
        "sector_intelligence": {"sophistication_stage": 5, "sophistication_label": "Estágio 5 · Sofisticação Máxima"},
        "client_instagram": {"captured": True, "username": "clinicakwan", "followers_count": 1949, "engagement_rate_pct": 0.38},
        "market_snapshot": {"absa_critical": [{"aspect": "preco", "negative_rate": 99.5}]},
        "pillar2_market": {
            "local_competition_map": [
                {"name": "Dental Esthetic Center", "authority_score": 9, "differentiation_score": 6},
                {"name": "Clínica Kwan", "authority_score": 7, "differentiation_score": 9},
            ]
        },
        "pillar4_studio": {
            "reels_50_50_blocks": [
                {"stage": "GANCHO", "role": "swipe_50", "spoken_copy": "Abertura provada.", "evidence_code": "E002"},
                {"stage": "PROVA", "role": "identity_50", "spoken_copy": "[SUA PROVA REAL: caso clínico]", "evidence_code": ""},
            ],
            "caption_blueprint": {"hook_line": "Hook", "body": "[SEU TOQUE AUTORAL: história real]", "cta_line": "Comente CRITERIO"},
        },
    }
    html_out = build_xray_editorial_html(payload)
    assert "Abhaya Libre" in html_out
    assert "#090909" in html_out or "#131E34" in html_out
    assert "#C7A86F" in html_out
    assert "#EFEBE0" in html_out
    assert "<svg " in html_out
    assert "[SEU TOQUE AUTORAL" in html_out
    assert "Marco Zero Intelligence" not in html_out
    assert "dossiê" not in html_out.lower()
    assert "UM PRODUTO VRTICE" in html_out
    assert "#cap-01" in html_out and "#cap-05" in html_out
    assert "<script>alert(1)</script>" not in html_out
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_out

    # Garante que validador do Pilar 4 rejeita placeholders quebrados de outros nichos
    from modules.prisma_engine.xray_deep_analyzer import validate_pillar_json

    ok_broken, reason_broken = validate_pillar_json(
        "pillar4_studio",
        {
            "reels_50_50_blocks": [{"stage": "01", "role": "identity_50", "spoken_copy": "[NOME DO GUIA] em [CATEGORIAS]"}],
            "caption_blueprint": {"hook_line": "h", "body": "[SEU TOQUE AUTORAL: ok]", "cta_line": "c"},
            "whatsapp_closing_playbook": {"cta_keyword": "OK"},
            "quick_win_72h": ["d1", "d2", "d3"],
        },
        valid_codes=set(),
        required_keys=("reels_50_50_blocks", "caption_blueprint", "whatsapp_closing_playbook", "quick_win_72h"),
    )
    assert ok_broken is False and "placeholder_quebrado" in reason_broken


def test_xray_playwright_pdf_generation():
    payload = {
        "business_name": "Clínica Teste Sovereign",
        "segment": "Odontologia Estética",
        "city_or_scope": "Curitiba",
        "source_telemetry": {"total_evidence_corpus": 120, "sources": [{"source": "youtube", "items": 40}]},
        "pillar4_studio": {
            "reels_50_50_blocks": [
                {"stage": "GANCHO", "role": "swipe_50", "spoken_copy": "Abertura direta.", "evidence_code": "E001"},
                {"stage": "PROVA", "role": "identity_50", "spoken_copy": "[SUA PROVA REAL: caso real]", "evidence_code": ""},
            ],
            "caption_blueprint": {"hook_line": "Hook", "body": "[SEU TOQUE AUTORAL: detalhe real]", "cta_line": "Comente OK"},
            "quick_win_72h": ["Dia 1", "Dia 2", "Dia 3"],
        },
    }
    pdf_bytes = render_xray_pdf_bytes(payload, engine="playwright")
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 40_000

    from modules.exports.xray_pdf_generator import save_xray_pdf

    _p, _b, dl_name = save_xray_pdf("rx_test_filename", payload)
    assert dl_name.startswith("Estudo-Raio-X-VRTICE-")
    assert "Dossie" not in dl_name


def test_xray_regulatory_lock_across_all_4_pillars_and_50_50_slot_guard():
    from modules.prisma_engine.xray_deep_analyzer import validate_pillar_json
    from modules.prisma_engine.xray_validators import (
        is_regulated_niche,
        sanitize_and_validate_authorial_slots,
    )

    assert is_regulated_niche("Odontologia Estética", "odontologia") is True
    assert is_regulated_niche("E-commerce de Roupas", "varejo") is False

    # 1) Bloqueio regulatório nos 4 pilares quando regulated=True
    p1_bad = {
        "client_profile_audit": {"summary": "Diagnóstico"},
        "buyer_anthropology": {"thesis": "Nosso método garante resultado estético sem dor."},
        "deep_objections": [
            {"title": "Dor", "evidence_codes": ["E001"], "verbatim_anchor": "Eu tenho medo"}
        ]
        * 3,
    }
    ok1, err1 = validate_pillar_json(
        "pillar1_persona",
        p1_bad,
        valid_codes={"E001"},
        required_keys=("client_profile_audit", "buyer_anthropology", "deep_objections"),
        regulated=True,
    )
    assert ok1 is False and "promessa_regulatoria_proibida" in err1

    p2_bad = {
        "market_reality_thesis": "Asseguramos retorno clínico imediato.",
        "local_competition_map": [{"name": "A"}],
        "seo_and_search_intelligence": {"top": "x"},
        "meta_ads_teardown": {"notes": "y"},
        "competitor_blindspot": {"gap": "z"},
    }
    ok2, err2 = validate_pillar_json(
        "pillar2_market",
        p2_bad,
        valid_codes={"E001"},
        required_keys=(
            "market_reality_thesis",
            "local_competition_map",
            "seo_and_search_intelligence",
            "meta_ads_teardown",
            "competitor_blindspot",
        ),
        regulated=True,
    )
    assert ok2 is False and "promessa_regulatoria_proibida" in err2

    # 2) Citações literais de concorrentes em saturated_promises_to_avoid não devem bloquear o Pilar 3
    p3_quoted_ok = {
        "positioning_opportunity": {
            "title": "Planejamento Digital 3D",
            "executive_argument": "Mostramos a simulação antes do procedimento.",
            "saturated_promises_to_avoid": ["Garantimos sorriso perfeito em 24h"],
            "common_enemy": "Clínica que garante resultado milagroso",
        },
        "proprietary_mechanism": {"name": "Protocolo 3D"},
        "errc_action_plan": {"eliminar": ["Promessa que garante tudo"], "criar": ["Teste em boca"]},
    }
    ok3_ok, _ = validate_pillar_json(
        "pillar3_branding",
        p3_quoted_ok,
        valid_codes={"E001"},
        required_keys=("positioning_opportunity", "proprietary_mechanism", "errc_action_plan"),
        regulated=True,
    )
    assert ok3_ok is True

    # Mas voz autoral com 'garantindo' no Pilar 3 deve bloquear
    p3_bad = {
        **p3_quoted_ok,
        "proprietary_mechanism": {"name": "Protocolo garantindo resultado definitivo"},
    }
    ok3_bad, err3 = validate_pillar_json(
        "pillar3_branding",
        p3_bad,
        valid_codes={"E001"},
        required_keys=("positioning_opportunity", "proprietary_mechanism", "errc_action_plan"),
        regulated=True,
    )
    assert ok3_bad is False and "promessa_regulatoria_proibida" in err3

    # 3) Pilar 4: bloqueia promessa regulatória E rejeita copy em 1ª pessoa dentro de [SEU TOQUE AUTORAL: ...] / [SUA PROVA REAL: ...]
    p4_first_person = {
        "reels_50_50_blocks": [
            {"stage": "GANCHO", "role": "swipe_50", "spoken_copy": "Critério de decisão.", "evidence_code": "E001"},
            {
                "stage": "PROVA",
                "role": "identity_50",
                "spoken_copy": "[SUA PROVA REAL: Na semana passada atendemos um paciente com desgaste severo e fizemos 8 lentes.]",
                "evidence_code": "",
            },
        ],
        "caption_blueprint": {
            "hook_line": "Critério antes da estética",
            "body": "[SEU TOQUE AUTORAL: Eu atendi um caso complexo ontem no consultório.]",
            "cta_line": "Comente CRITERIO",
        },
        "whatsapp_closing_playbook": {"cta_keyword": "CRITERIO"},
        "quick_win_72h": ["Dia 1", "Dia 2", "Dia 3"],
    }
    ok4, err4 = validate_pillar_json(
        "pillar4_studio",
        p4_first_person,
        valid_codes={"E001"},
        required_keys=("reels_50_50_blocks", "caption_blueprint", "whatsapp_closing_playbook", "quick_win_72h"),
        regulated=True,
    )
    assert ok4 is False and "slot_autoral_preenchido_em_primeira_pessoa" in err4

    # Sanitização substitui o slot em 1ª pessoa por instrução neutra orientativa
    violations, sanitized = sanitize_and_validate_authorial_slots(p4_first_person)
    assert len(violations) == 2
    assert "atendemos" not in sanitized["reels_50_50_blocks"][1]["spoken_copy"].lower()
    assert "eu atendi" not in sanitized["caption_blueprint"]["body"].lower()
    assert "[SUA PROVA REAL:" in sanitized["reels_50_50_blocks"][1]["spoken_copy"]
    assert "[SEU TOQUE AUTORAL:" in sanitized["caption_blueprint"]["body"]
