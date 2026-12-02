"""
Fase D: Taggeamento no Estúdio e Conferência em Tempo Real com Apify (Briefing §8, §9).

Testa:
1. Salvamento de roteiro/peça no Estúdio com gancho registrado para rastreio.
2. Conferência de posts capturados pelo Apify casando pela primeira linha (gancho).
3. Regra de ouro: posts publicados fora do Estúdio são descartados das métricas de desempenho.
"""
from test_fase3_flow import client, create_fase3_tenant, db_session  # noqa: F401


def test_studio_save_script_registers_hook(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "studio_a")
    res = client.post(
        "/api/content/save-script",
        headers=headers,
        json={
            "title": "Por que o cliente hesita antes de fechar",
            "format": "Reels",
            "pillar": "Autoridade Técnica",
            "objective": "Atrair clientes qualificados",
            "hook": "O motivo oculto pelo qual seus orçamentos não viram contratos",
            "body": "Roteiro completo de 30s...",
            "cta": "Toque no link da bio para entender o método",
            "template_name": "Roteiro de Quebra de Objeção"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["hook"] == "O motivo oculto pelo qual seus orçamentos não viram contratos"
    assert "tracking_code" in data


def test_apify_attribution_reconciliation_and_filtering(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "studio_b")

    # 1. Salva 1 peça no Estúdio com gancho específico
    client.post(
        "/api/content/save-script",
        headers=headers,
        json={
            "title": "A grande armadilha de preços baixos",
            "format": "Carrossel",
            "pillar": "Visão de Mercado",
            "objective": "Posicionamento Soberano",
            "hook": "A armadilha invisível de quem compete por preço no digital",
            "body": "Slide 1...",
            "template_name": "Carrossel Autoral"
        }
    )

    # 2. Simula posts capturados pelo Apify na linkpage_data do tenant
    tenant.linkpage_data = {
        "instagram_real": {
            "recent_posts": [
                {
                    "shortcode": "POST_OFICIAL_1",
                    "url": "https://www.instagram.com/p/POST_OFICIAL_1/",
                    "caption": "A armadilha invisível de quem compete por preço no digital\n\nNeste post explico o passo a passo...",
                    "likes": 120,
                    "comments": 25,
                    "media_type": "Carrossel",
                    "timestamp": "2026-10-25T14:00:00Z"
                },
                {
                    "shortcode": "POST_AVULSO_2",
                    "url": "https://www.instagram.com/p/POST_AVULSO_2/",
                    "caption": "Foto do café da manhã no escritório.\n\nÓtimo dia a todos!",
                    "likes": 50,
                    "comments": 10,
                    "media_type": "Foto",
                    "timestamp": "2026-10-26T09:00:00Z"
                }
            ]
        }
    }
    db_session.commit()

    # 3. Executa a auditoria e reconciliação
    audit_res = client.get("/api/content/attribution", headers=headers)
    assert audit_res.status_code == 200
    data = audit_res.json()

    summary = data["summary"]
    assert summary["audited_posts_total"] == 2
    assert summary["attributed_posts_count"] == 1, "Apenas o post com gancho do Estúdio deve ser atribuído"
    assert summary["unattributed_posts_count"] == 1, "O post avulso deve ser contabilizado como não atribuído"

    # Confirma métricas de desempenho: APENAS o post oficial é computado
    perf = data["performance"]
    assert perf["attributed_likes"] == 120, "Likes de posts avulsos não podem entrar no desempenho do Estúdio"
    assert perf["attributed_comments"] == 25, "Comentários de posts avulsos não podem entrar no desempenho do Estúdio"

    # Confirma auditoria post a post
    items = data["audit_items"]
    assert len(items) == 2
    official = next(i for i in items if i["shortcode"] == "POST_OFICIAL_1")
    assert official["is_attributed"] is True
    assert official["status_label"] == "Atribuído ao Estúdio"
    assert official["match_method"] == "hook_match"

    avulso = next(i for i in items if i["shortcode"] == "POST_AVULSO_2")
    assert avulso["is_attributed"] is False
    assert "Não Contabilizada" in avulso["status_label"]
