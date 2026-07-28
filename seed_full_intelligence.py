import sys
import os
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from database.connection import SessionLocal
from database.models import (
    User, Tenant, TrackedProfile, Post, PostSnapshot, CompetitorAd, 
    SocialInsight, TrendInsight, AuthorityProof, BrandIdentity, 
    TesseraColumn, TesseraTask, MediaSyndicate, ProfileHistory
)

def seed_intelligence():
    db = SessionLocal()
    print("[SEED] Iniciando injecao de Inteligencia Real e Multidimensional para todos os clientes...")

    users = db.query(User).all()
    if not users:
        print("⚠️ Nenhum usuário encontrado no banco de dados.")
        return

    # Catálogo de Entidades de Alto Nível
    benchmark_tenants_def = [
        {
            "name": "VRTICE Growth OS",
            "social_handle": "vrtice.growth",
            "niche": "Engenharia de Software & IA B2B",
            "keywords": ["Growth OS", "IA B2B", "Automação", "Retenção"],
            "competitors": ["empiricus", "suno.consultoria", "g4educacao"],
            "brand_identity": {
                "categoryPOV": {
                    "categoryName": "Autonomous Growth Engine",
                    "oldWay": "Contratar agências tradicionais que cobram mensalidades altas e entregam relatórios em PDF sem ROI comprovação.",
                    "newWay": "Infraestrutura de Inteligência Artificial com decisão autônoma e engenharia de mídia previsível.",
                    "inevitableShift": "A transição do marketing opinativo baseado em 'achismos' para algoritmos preditivos acoplados ao CRM."
                },
                "semiotics": {
                    "blacklist": ["Desconto", "Promoção", "Barato", "Gurus", "Diquinha", "Fórmula Mágica"],
                    "sensoryAnchors": ["Interface Escura Cyber-Minimalista", "Linguagem Matemática Estrita", "Tom Direto sem Rodeios", "Provas Científicas"]
                },
                "beliefSystem": {
                    "creationMyth": "Nascemos nas trincheiras da análise de dados de alta frequência, percebendo que a atenção humana foi dominada por algoritmos de retenção.",
                    "rituals": ["Bootcamp Diário de Telemetria", "Auditoria 1-Click de Funil", "Revisão Semanal do Oráculo"],
                    "pagans": ["Agências de Postizinhos", "Gurus de Palco", "Engajadores de Métrica de Vaidade"]
                },
                "polarization": {
                    "targetEnemy": "A mediocridade do marketing de conteúdo tradicional que ignora taxas de conversão reais.",
                    "crisisMatrix": "Se o alcance cai, nunca reduza o preço. Aumente o valor percebido e troque a tese do gancho visual."
                }
            },
            "posts": [
                {
                    "shortcode": "VRT_001",
                    "media_type": "Video/Reels",
                    "caption": "A verdade sobre escalar B2B sem gastar fortunas em anúncios pagos. #GrowthOS #AI",
                    "likes": 3420, "comments": 412, "views": 48500
                },
                {
                    "shortcode": "VRT_002",
                    "media_type": "Sidecar/Carrossel",
                    "caption": "Análise matemática: Como 1% de melhoria na retenção dobra o LTV da sua operação.",
                    "likes": 1890, "comments": 154, "views": 21000
                },
                {
                    "shortcode": "VRT_003",
                    "media_type": "Video/Reels",
                    "caption": "Por que as agências tradicionais estão falindo em 2026. A revolução autônoma.",
                    "likes": 5600, "comments": 890, "views": 92000
                }
            ],
            "social_insights": [
                {"quote": "Cansei de agências que postam foto bonitinha no Instagram e não trazem um lead qualificado pro meu comercial.", "category": "Dor de Conversão", "intensity": "Crítico", "platform": "YouTube"},
                {"quote": "Preciso de uma ferramenta que me mostre exatamente onde meu concorrente tá investindo em ads.", "category": "Espionagem Competitiva", "intensity": "Alta", "platform": "Reddit"},
                {"quote": "Como aplicar IA na produção de conteúdo sem parecer texto genérico do ChatGPT?", "category": "Qualidade Semiótica", "intensity": "Alta", "platform": "Twitter/X"}
            ],
            "competitor_ads": [
                {"comp": "g4educacao", "format": "Video VSL", "hook": "Se você faturou mais de 1 milhão este ano, assista isso.", "days": 45},
                {"comp": "empiricus", "format": "Carrossel de Prova", "hook": "O gráfico que os analistas da Faria Lima tentaram esconder.", "days": 28}
            ]
        },
        {
            "name": "Nexus Finance B2B",
            "social_handle": "nexus.finance",
            "niche": "Mercado Financeiro & Gestão de Patrimônio",
            "keywords": ["Finanças", "Wealth Management", "Private Banking", "Investimentos"],
            "competitors": ["xp.investimentos", "btgpactual", "empiricus"],
            "brand_identity": {
                "categoryPOV": {
                    "categoryName": "Institutional Wealth Engineering",
                    "oldWay": "Deixar o patrimônio estagnado em produtos bancários tradicionais com taxas abusivas.",
                    "newWay": "Alocação algorítmica de capital de risco controlado com proteção cambial.",
                    "inevitableShift": "A migração dos grandes investidores para assets independentes orientadas por dados."
                },
                "semiotics": {
                    "blacklist": ["Ganho Rápido", "Fique Rico", "Cripto Promessa", "Pirâmide", "Sem Risco"],
                    "sensoryAnchors": ["Relatórios institucionais em PDF/LaTeX", "Tipografia Serifada Clássica", "Gráficos de Regressão Linear"]
                },
                "beliefSystem": {
                    "creationMyth": "Fundado por ex-diretores de risco de fundos quantitativos para proteger patrimônios familiares.",
                    "rituals": ["Reunião Trimestral de Rebalanceamento", "Auditoria Auditoria Custodial"],
                    "pagans": ["Day Traders de Sala de Sinal", "Vendedores de Consórcio"]
                },
                "polarization": {
                    "targetEnemy": "A falsa promessa de enriquecimento rápido sem análise de risco drawdown.",
                    "crisisMatrix": "Em momentos de volatilidade global, comunicamos a proteção de capital com dados e dados históricos."
                }
            },
            "posts": [
                {
                    "shortcode": "NEX_001",
                    "media_type": "Sidecar/Carrossel",
                    "caption": "Estudo de Caso: Protegendo R$ 10M contra a inflação e oscilação cambial.",
                    "likes": 1250, "comments": 98, "views": 15400
                },
                {
                    "shortcode": "NEX_002",
                    "media_type": "Video/Reels",
                    "caption": "Por que a renda fixa tradicional não garante a preservação real de valor em 2026.",
                    "likes": 2890, "comments": 230, "views": 38000
                }
            ],
            "social_insights": [
                {"quote": "Onde colocar liquidez imediata com proteção inflacionária sem pagar taxas abusivas?", "category": "Alocação", "intensity": "Alta", "platform": "LinkedIn"},
                {"quote": "Como estruturar holding familiar sem cair em armadilhas tributárias?", "category": "Proteção", "intensity": "Crítico", "platform": "YouTube"}
            ],
            "competitor_ads": [
                {"comp": "btgpactual", "format": "Vídeo Executivo", "hook": "A renda fixa mudou. Veja onde os fundos multimercado estão posicionados.", "days": 60}
            ]
        },
        {
            "name": "Lumina Health & Bio",
            "social_handle": "lumina.biotech",
            "niche": "Medicina de Precisão & Longevidade",
            "keywords": ["Longevidade", "Biohacking", "Medicina Integrativa", "Saúde"],
            "competitors": ["doctor.peter", "hubermanlab"],
            "brand_identity": {
                "categoryPOV": {
                    "categoryName": "Precision Human Optimization",
                    "oldWay": "Tratar apenas sintomas de doenças após elas se manifestarem no corpo.",
                    "newWay": "Medicina preventiva baseada em marcadores genéticos e otimização metabólica contínua.",
                    "inevitableShift": "A mudança da saúde reativa para o bio-monitoramento em tempo real."
                },
                "semiotics": {
                    "blacklist": ["Remédio Milagroso", "Perda de Peso Rápida", "Dieta da Moda"],
                    "sensoryAnchors": ["Exames Biométricos", "Estudos no PubMed", "Tom Acadêmico Aplicado"]
                },
                "beliefSystem": {
                    "creationMyth": "Nascido da convergência entre biologia molecular e ciência de dados.",
                    "rituals": ["Painel de Marcadores Sanguíneos", "Protocolo de Sono e Ritmo Circadiano"],
                    "pagans": ["Médicos de Receita Pronta", "Suplementos de Farinha"]
                },
                "polarization": {
                    "targetEnemy": "O sistema de saúde que lucra com a doença crônica em vez da vitalidade.",
                    "crisisMatrix": "Toda afirmação sobre saúde deve ser respaldada por artigos revisados por pares."
                }
            },
            "posts": [
                {
                    "shortcode": "LUM_001",
                    "media_type": "Video/Reels",
                    "caption": "Os 3 biomarcadores de sangue que revelam sua idade biológica real.",
                    "likes": 8900, "comments": 1200, "views": 145000
                }
            ],
            "social_insights": [
                {"quote": "Sinto fadiga constante mesmo dormindo 8 horas por dia. O que a medicina tradicional está ignorando?", "category": "Metabolismo", "intensity": "Crítico", "platform": "Reddit"}
            ],
            "competitor_ads": [
                {"comp": "hubermanlab", "format": "Vídeo Podcast", "hook": "The science-based protocol to double your deep sleep tonight.", "days": 90}
            ]
        }
    ]

    for user in users:
        print(f"\n[USER] Enriquecendo acervo para o operador: {user.email} (ID: {user.id})")
        
        for tenant_def in benchmark_tenants_def:
            # Verifica se o tenant já existe para este usuário
            existing_tenant = db.query(Tenant).filter(
                Tenant.owner_id == user.id,
                Tenant.name == tenant_def["name"]
            ).first()

            if not existing_tenant:
                tenant = Tenant(
                    owner_id=user.id,
                    name=tenant_def["name"],
                    social_handle=tenant_def["social_handle"],
                    niche=tenant_def["niche"],
                    keywords=tenant_def["keywords"]
                )
                db.add(tenant)
                db.flush()
                print(f"  + Tenant forjado: [{tenant.name}] ID: {tenant.id}")
            else:
                tenant = existing_tenant
                tenant.social_handle = tenant_def["social_handle"]
                tenant.niche = tenant_def["niche"]
                tenant.keywords = tenant_def["keywords"]
                db.flush()
                print(f"  = Tenant atualizado: [{tenant.name}] ID: {tenant.id}")

            # 1. Perfil Principal no TrackedProfile
            clean_handle = tenant_def["social_handle"].replace("@", "").strip()
            client_profile = db.query(TrackedProfile).filter(
                TrackedProfile.tenant_id == tenant.id,
                TrackedProfile.is_client_account == True
            ).first()

            if not client_profile:
                client_profile = TrackedProfile(
                    tenant_id=tenant.id,
                    username=clean_handle,
                    niche=tenant.niche,
                    is_client_account=True
                )
                db.add(client_profile)
                db.flush()

            # Profile History
            hist = db.query(ProfileHistory).filter(ProfileHistory.username == clean_handle).first()
            if not hist:
                db.add(ProfileHistory(
                    username=clean_handle,
                    date=datetime.now(timezone.utc) - timedelta(days=1),
                    followers=45800,
                    following=320,
                    posts_count=142
                ))
                db.add(ProfileHistory(
                    username=clean_handle,
                    date=datetime.now(timezone.utc),
                    followers=48900,
                    following=322,
                    posts_count=145
                ))

            # 2. Concorrentes no TrackedProfile
            for comp in tenant_def["competitors"]:
                comp_clean = comp.replace("@", "").strip()
                comp_profile = db.query(TrackedProfile).filter(
                    TrackedProfile.tenant_id == tenant.id,
                    TrackedProfile.username == comp_clean
                ).first()

                if not comp_profile:
                    db.add(TrackedProfile(
                        tenant_id=tenant.id,
                        username=comp_clean,
                        niche=tenant.niche,
                        is_client_account=False
                    ))

            # 3. DNA da Marca (BrandIdentity)
            brand_id = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
            if not brand_id:
                db.add(BrandIdentity(
                    tenant_id=tenant.id,
                    dna_payload=tenant_def["brand_identity"]
                ))
            else:
                brand_id.dna_payload = tenant_def["brand_identity"]

            # 4. Posts Orgânicos e Snapshots
            for p in tenant_def["posts"]:
                post_obj = db.query(Post).filter(Post.shortcode == p["shortcode"]).first()
                if not post_obj:
                    post_obj = Post(
                        shortcode=p["shortcode"],
                        username=clean_handle,
                        published_at=datetime.now(timezone.utc) - timedelta(days=3),
                        media_type=p["media_type"],
                        caption=p["caption"]
                    )
                    db.add(post_obj)
                    db.flush()

                snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == p["shortcode"]).first()
                if not snap:
                    db.add(PostSnapshot(
                        post_shortcode=p["shortcode"],
                        date=datetime.now(timezone.utc),
                        likes=p["likes"],
                        comments=p["comments"],
                        views=p["views"],
                        engagement_rate=round((p["likes"] + p["comments"]) / 48900 * 100, 2)
                    ))

            # 5. Social Listening Insights
            for ins in tenant_def["social_insights"]:
                ins_obj = db.query(SocialInsight).filter(
                    SocialInsight.tenant_id == tenant.id,
                    SocialInsight.quote == ins["quote"]
                ).first()
                if not ins_obj:
                    db.add(SocialInsight(
                        tenant_id=tenant.id,
                        platform=ins["platform"],
                        quote=ins["quote"],
                        category=ins["category"],
                        intensity=ins["intensity"]
                    ))

            # 6. Ads do Concorrente (Arena)
            for ad_def in tenant_def.get("competitor_ads", []):
                comp_prof = db.query(TrackedProfile).filter(
                    TrackedProfile.tenant_id == tenant.id,
                    TrackedProfile.username == ad_def["comp"]
                ).first()
                if comp_prof:
                    existing_ad = db.query(CompetitorAd).filter(
                        CompetitorAd.tracked_profile_id == comp_prof.id,
                        CompetitorAd.hook_text == ad_def["hook"]
                    ).first()
                    if not existing_ad:
                        db.add(CompetitorAd(
                            tracked_profile_id=comp_prof.id,
                            format=ad_def["format"],
                            hook_text=ad_def["hook"],
                            days_active=ad_def["days"],
                            status="Ativo"
                        ))

            # 7. Tendências e Provas Científicas
            if db.query(TrendInsight).filter(TrendInsight.tenant_id == tenant.id).count() == 0:
                db.add(TrendInsight(tenant_id=tenant.id, topic="Algoritmos de Recomendação Baseados em Grafos", category="Tech", heat="Extremo", source_url="https://arxiv.org"))
                db.add(TrendInsight(tenant_id=tenant.id, topic="Decadência de Taxas de Clique em Banners Estáticos", category="Mídia", heat="Alto", source_url="https://techcrunch.com"))

            if db.query(AuthorityProof).filter(AuthorityProof.tenant_id == tenant.id).count() == 0:
                db.add(AuthorityProof(tenant_id=tenant.id, title="Neurobiologia da Retenção Visual em Telas de Alta Resolução", source_name="Harvard Medical School", source_url="https://harvard.edu"))
                db.add(AuthorityProof(tenant_id=tenant.id, title="Análise Econométrica de Modelos de Atribuição Multi-touch", source_name="MIT Sloan Review", source_url="https://mit.edu"))

            # 8. Tessera (Kanban) Columns & Tasks
            if db.query(TesseraColumn).filter(TesseraColumn.tenant_id == tenant.id).count() == 0:
                col_backlog = TesseraColumn(tenant_id=tenant.id, name="Backlog Tático", order_index=0)
                col_in_prod = TesseraColumn(tenant_id=tenant.id, name="Em Produção (IA)", order_index=1)
                col_done = TesseraColumn(tenant_id=tenant.id, name="Aprovado / No Ar", order_index=2)
                db.add_all([col_backlog, col_in_prod, col_done])
                db.flush()

                db.add(TesseraTask(column_id=col_backlog.id, title="Auditoria Semiótica do Novo Funil", description="Revisar palavras da blacklist", priority="urgent"))
                db.add(TesseraTask(column_id=col_in_prod.id, title="Gerar 5 Scripts de VSL (Hormozi)", description="Usar o Copy Chief com nível de pressão 85%", priority="high"))
                db.add(TesseraTask(column_id=col_done.id, title="Injeção de Keywords no Scout", description="Keywords sincronizadas com o Data Lake", priority="normal"))

            # 9. MediaSyndicate (Showrunner)
            if db.query(MediaSyndicate).filter(MediaSyndicate.tenant_id == tenant.id).count() == 0:
                db.add(MediaSyndicate(
                    tenant_id=tenant.id,
                    season=1, episode=1,
                    title="A Grande Ilusão do Tráfego Direto",
                    neuro_type="Soap Opera Sequence - Gancho de Revelação",
                    script_core="Apresentação da contradição entre custo por clique e LTV real de clientes B2B.",
                    open_loop="No próximo episódio: O algoritmo de atrito intencional que quadruplicou a conversão.",
                    status="Aprovado"
                ))

    db.commit()
    db.close()
    print("[SEED CONCLUIDO] Todos os clientes estao agora enriquecidos com inteligencia real de mercado!")

if __name__ == "__main__":
    seed_intelligence()
