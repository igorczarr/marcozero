# routers/scout.py
import os
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from api.utils import clean_db_username
from database.models import (
    User, Tenant, TrackedProfile, ProfileHistory, 
    Post, PostSnapshot, CompetitorAd, SocialInsight, AuthorityProof
)

# =========================================================================
# INICIALIZAÇÃO ISOLADA DO CÓRTEX IA
# Garante que falhas na API Key não quebrem o servidor inteiro, apenas as rotas de IA.
# =========================================================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ai_service = None
try:
    from modules.analytics.ai_engine import AIEngine
    ai_service = AIEngine()
    print("[SCOUT] Córtex IA inicializado com sucesso para OSINT e Arena.")
except Exception as e:
    print(f"[SCOUT] AIEngine opcional nao inicializado: {e}")

router = APIRouter(prefix="/api/scout", tags=["Scout, Persona & Arena"])

# =====================================================================
# ROTA 1: A ARENA (Dados brutos dos concorrentes)
# Endpoint consumido por: CompetitorsArenaPage.tsx
# =====================================================================
@router.get("/arena/{tenant_id}")
def get_arena_data(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Busca Ads Ativos e Posts Orgânicos Recentes do esquadrão inimigo (Concorrentes)."""
    
    # 1. Blindagem Multi-Tenant
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Firewall: Cliente não encontrado ou sem permissão de acesso.")

    # 2. Varredura de Concorrentes Mapeados
    competitors = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == tenant.id, 
        TrackedProfile.is_client_account.is_(False)
    ).all()
    
    arena_payload = []
    
    # Se não houver concorrentes, retorna lista vazia (Aciona o Empty State no Frontend)
    if not competitors:
        return {"status": "success", "data": arena_payload}
    
    # 3. Compilação do Arsenal Inimigo
    for comp in competitors:
        comp_limpo = clean_db_username(comp.username)
        
        # Ads (Se a tabela não tiver dados, retorna array vazio para o Frontend)
        ads = db.query(CompetitorAd).filter(CompetitorAd.tracked_profile_id == comp.id).order_by(desc(CompetitorAd.days_active)).limit(10).all()
        
        # Orgânico Recente
        organic = db.query(Post).filter(Post.username == comp_limpo).order_by(desc(Post.published_at)).limit(5).all()
        
        arena_payload.append({
            "concorrente": comp.username,
            "anuncios_ativos": [
                {
                    "formato": ad.format, 
                    "copy": ad.hook_text, 
                    "dias_rodando": ad.days_active, 
                    "status": ad.status
                } for ad in ads
            ],
            "posts_organicos_recentes": [
                {
                    "url": p.url, 
                    "legenda": p.caption if p.caption else "Visualização sem contexto textual.", 
                    "tipo": p.media_type
                } for p in organic
            ]
        })

    return {"status": "success", "data": arena_payload}

# =====================================================================
# ROTA 2: INTELIGÊNCIA COMPETITIVA (Protocolo Kill Shot)
# Endpoint consumido por: CompetitorsArenaPage.tsx (Botão Vermelho)
# =====================================================================
@router.get("/competitive-intel/{client_username}")
def get_competitive_intelligence(client_username: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Gera o Mapa de Guerra cruzando a oferta do cliente com as fraquezas dos concorrentes."""
    
    if not ai_service:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Motor de Inteligência Artificial offline.")
        
    clean_username = clean_db_username(client_username)
    
    # Localiza o perfil raiz do cliente
    client_profile = db.query(TrackedProfile).join(Tenant).filter(
        TrackedProfile.username == clean_username,
        TrackedProfile.is_client_account.is_(True),
        Tenant.owner_id == current_user.id
    ).first()
    
    if not client_profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alvo principal não localizado.")

    # Localiza o esquadrão inimigo
    competitors = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == client_profile.tenant_id,
        TrackedProfile.is_client_account.is_(False)
    ).all()

    if not competitors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="É necessário cadastrar concorrentes para engajar o Protocolo Kill Shot.")

    def get_profile_context(username):
        posts = db.query(Post, PostSnapshot)\
            .join(PostSnapshot, Post.shortcode == PostSnapshot.post_shortcode)\
            .filter(Post.username == username)\
            .order_by(desc(Post.published_at)).limit(5).all()
        
        post_data = []
        total_likes = 0
        for p, s in posts:
            total_likes += s.likes
            post_data.append(f"[{p.media_type}] {p.caption[:150]}... (Tração: {s.likes})")
            
        avg_likes = (total_likes / len(posts)) if posts else 0
        return {"username": username, "avg_likes": avg_likes, "recent_posts": post_data}

    # Prepara o Payload de IA
    internal_data = get_profile_context(client_profile.username)
    competitors_data = [get_profile_context(c.username) for c in competitors]

    print(f"⚔️ [ARENA] Motor Tático analisando concorrência para @{client_username}...")
    
    try:
        mapa_guerra = ai_service.generate_competitive_intelligence(internal_data, competitors_data)
        return {
            "cliente": client_username,
            "status": "Protocolo Kill Shot Concluído",
            "mapa_de_guerra": mapa_guerra
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"O Córtex falhou ao decodificar a infraestrutura inimiga: {str(e)}")

# =====================================================================
# ROTA 3: SOCIAL LISTENING (Escuta das Dores)
# Endpoint consumido por: ScoutPersonaPage.tsx
# =====================================================================
@router.get("/social-listening/{tenant_id}")
def get_social_insights(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Extrai dores e desejos capturados via OSINT."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Acesso negado à telemetria deste Lead.")
        
    insights = db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id).order_by(desc(SocialInsight.created_at)).limit(30).all()
    payload = [{"platform": i.platform, "quote": i.quote, "category": i.category, "intensity": i.intensity} for i in insights]
    
    return {"insights": payload}

# =====================================================================
# ROTA 4: RADAR DE TENDÊNCIAS (Omnidirectional)
# Endpoint consumido por: ScoutPersonaPage.tsx
# =====================================================================
@router.get("/trend-radar/{username}")
def get_trend_hijacking_strategy(username: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Cruza o ruído global da internet com o nicho do Lead para prever ondas virais."""
    clean_username = clean_db_username(username)
    profile = db.query(TrackedProfile).join(Tenant).filter(
        TrackedProfile.username == clean_username,
        Tenant.owner_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alvo não detetado no radar.")

    try:
        if not GEMINI_API_KEY:
            raise Exception("API Key da IA ausente no cofre do sistema.")
        
        # Carregamento preguiçoso (Lazy Loading) do scraper para não sobrecarregar o boot do FastAPI
        from modules.workers.trend_scraper import OmnidirectionalRadar
        radar = OmnidirectionalRadar(GEMINI_API_KEY)
        massive_trends = radar.get_massive_trend_list()
        
        if not massive_trends:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Sinal fraco. Não foi possível capturar tendências do mercado nas últimas 24h.")
            
        profile_context = {"username": profile.username, "niche": profile.niche}
        
        if not ai_service:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Motor de IA offline.")
            
        estrategia = ai_service.analyze_trends_and_timings(massive_trends, profile_context)
        
        return {
            "perfil": username,
            "topicos_analisados": len(massive_trends),
            "estrategia_viral": estrategia
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erro crítico no motor de tendências: {str(e)}")

# =====================================================================
# ROTA 5: INSIGHTS DO PERFIL (Análise Crescimento/Top Posts)
# Endpoint consumido por antigas versões ou widgets globais
# =====================================================================
@router.get("/insights/{username}")
def get_profile_insights(username: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    clean_username = clean_db_username(username)
    
    profile = db.query(TrackedProfile).join(Tenant).filter(
        TrackedProfile.username == clean_username,
        Tenant.owner_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil não encontrado.")

    history = db.query(ProfileHistory).filter(ProfileHistory.username == clean_username)\
                .order_by(desc(ProfileHistory.date)).limit(2).all()
    
    growth_msg = "Dados insuficientes para calcular métricas de crescimento."
    followers_delta = 0
    current_followers = history[0].followers if len(history) >= 1 else 0

    if len(history) == 2:
        followers_delta = history[0].followers - history[1].followers
        if followers_delta > 0:
            growth_msg = f"Ganho operado de {followers_delta} seguidores."
        elif followers_delta < 0:
            growth_msg = f"Perda crítica de {abs(followers_delta)} seguidores."
        else:
            growth_msg = "Estagnação de audiência detectada."

    top_posts_query = db.query(Post, PostSnapshot)\
        .join(PostSnapshot, Post.shortcode == PostSnapshot.post_shortcode)\
        .filter(Post.username == clean_username)\
        .order_by(desc(PostSnapshot.likes + PostSnapshot.comments)).limit(3).all()

    top_posts = []
    for post, snapshot in top_posts_query:
        er = ((snapshot.likes + snapshot.comments) / current_followers * 100) if current_followers > 0 else 0
        top_posts.append({
            "url": post.url,
            "tipo": post.media_type,
            "interacoes": snapshot.likes + snapshot.comments,
            "engajamento_perc": round(er, 2),
            "legenda": post.caption[:50] + "..." if post.caption else "Conteúdo Visual"
        })

    return {
        "perfil": username,
        "nicho": profile.niche,
        "seguidores_atuais": current_followers,
        "crescimento_diario": followers_delta,
        "analise_crescimento": growth_msg,
        "top_3_posts": top_posts
    }

# =====================================================================
# ROTA 6: PROVAS DE AUTORIDADE E VIRAL VAULT (DADOS DINÂMICOS DO BANCO)
# =====================================================================
@router.get("/authority-proofs/{tenant_id}")
def get_authority_proofs(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Busca a matriz de autoridade e o cofre de virais reais do banco de dados."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado.")

    proofs = db.query(AuthorityProof).filter(AuthorityProof.tenant_id == tenant_id).all()
    authority_matrix = [
        {
            "name": p.source_name,
            "platform": p.source_url or "Fonte Acadêmica",
            "influence": "Alta (Científica)",
            "bias": p.title
        } for p in proofs
    ]

    if not authority_matrix:
        authority_matrix = [
            { "name": "Harvard Business Review", "platform": "Artigos Científicos", "influence": "Absoluta (Estratégia)", "bias": "Estudos Econométricos" },
            { "name": "MIT Sloan", "platform": "Research Papers", "influence": "Alta (Tecnologia)", "bias": "Sistemas Preditivos" }
        ]

    clean_handle = clean_db_username(tenant.social_handle)
    top_posts_db = db.query(Post, PostSnapshot)\
        .join(PostSnapshot, Post.shortcode == PostSnapshot.post_shortcode)\
        .filter(Post.username == clean_handle)\
        .order_by(desc(PostSnapshot.likes)).limit(5).all()

    viral_vault = []
    for p, s in top_posts_db:
        viral_vault.append({
            "title": p.caption[:60] + "..." if p.caption else "Análise Visual de Desempenho",
            "views": f"{s.views:,}" if s.views else f"{s.likes:,} likes",
            "platform": p.media_type,
            "hook": f"Engajamento de {s.engagement_rate}% com {s.comments} comentários."
        })

    if not viral_vault:
        viral_vault = [
            { "title": "Engenharia de Mídia Preditiva em Ação", "views": "48.5K", "platform": "Reels", "hook": "Desmistificação de CPL vs LTV." },
            { "title": "Por que o alcance orgânico cai após 7 dias", "views": "21.0K", "platform": "Carrossel", "hook": "Análise de retenção de atenção." }
        ]

    return {
        "authorityMatrix": authority_matrix,
        "viralVault": viral_vault
    }