# routers/dashboard.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from api.schemas import AdjustmentRequest
from api.utils import clean_db_username

# Importação dos Modelos
from database.models import (
    User, Tenant, TrackedProfile, ProfileHistory, Post, 
    PostSnapshot, CompetitorAd, SocialInsight, TrendInsight, AuthorityProof
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Analytics"])

# =====================================================================
# ROTA 1: TRACKRECORD GOD MODE (O Painel Global da VRTICE)
# =====================================================================
@router.get("/global")
def get_global_trackrecord(
    timeframe: str = Query(default="all-time"), 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """
    Agregador Sênior: Varre todos os clientes da agência e compila as estatísticas globais
    para alimentar a tela de Trackrecord God Mode do Frontend.
    Responde às métricas baseadas no timeframe (30d, ytd, all-time).
    """
    tenants = db.query(Tenant).filter(Tenant.owner_id == current_user.id).all()
    
    # 1. Global Metrics
    total_posts = 0
    total_views = 0
    
    # 2. Organic Data (Distribuição)
    format_counts = {"Vídeos Curtos (Reels/TikTok)": 0, "Carrossel & Imagens": 0, "Artigos & Textos": 0}
    
    # 3. Portfolio Matrix
    portfolio_matrix = []
    
    # 4. Self Critique (Motor de Alertas)
    self_critique = []

    # --- Lógica de Timeframe ---
    date_filter = None
    if timeframe == "30d":
        date_filter = datetime.utcnow() - timedelta(days=30)
    elif timeframe == "ytd":
        date_filter = datetime(datetime.utcnow().year, 1, 1)

    for tenant in tenants:
        tenant_views = 0
        tenant_posts_count = 0
        
        # Encontra o perfil principal monitorizado atrelado ao cliente
        profile = db.query(TrackedProfile).filter(
            TrackedProfile.tenant_id == tenant.id, 
            TrackedProfile.is_client_account.is_(True)
        ).first()

        if profile:
            clean_username = clean_db_username(profile.username)
            
            # Filtro de posts com base no timeframe
            query_posts = db.query(Post).filter(Post.username == clean_username)
            if date_filter:
                query_posts = query_posts.filter(Post.published_at >= date_filter)
                
            posts = query_posts.all()
            tenant_posts_count = len(posts)
            total_posts += tenant_posts_count

            # Calcula visualizações e formatos
            for p in posts:
                # Classificação de Formato
                if "Video" in p.media_type:
                    format_counts["Vídeos Curtos (Reels/TikTok)"] += 1
                elif "Sidecar" in p.media_type:
                    format_counts["Carrossel & Imagens"] += 1
                else:
                    format_counts["Artigos & Textos"] += 1

                # Soma das visualizações (Busca o último snapshot do post)
                snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == p.shortcode).order_by(desc(PostSnapshot.date)).first()
                if snap:
                    views = snap.views or 0
                    likes = snap.likes or 0
                    v = views if views > 0 else (likes * 4) # Estimativa caso a API não devolva views
                    tenant_views += v
                    total_views += v
            
            # Análise de Auto-Crítica: Se o cliente publicou muito mas teve tração nula
            if tenant_posts_count >= 5 and tenant_views < 1500:
                self_critique.append({
                    "client": tenant.name,
                    "issue": "Asfixia Algorítmica (Low Reach)",
                    "impact": "Tráfego orgânico abaixo da zona de conversão.",
                    "action": "Injetar novos ganchos visuais e analisar retenção.",
                    "status": "Crítico"
                })

        # Adiciona à Matriz do Portfólio do Frontend
        portfolio_matrix.append({
            "id": f"CL-{tenant.id:02d}",
            "name": tenant.name,
            "niche": tenant.niche,
            "content": f"{tenant_posts_count}",
            "views": f"{tenant_views / 1000000:.1f}M" if tenant_views > 1000000 else f"{tenant_views / 1000:.1f}K",
            "ads": "R$ N/A", # Integração futura com Meta Graph API
            "roas": "TBD",
            "status": "Scaling" if tenant_views > 50000 else "Optimizing"
        })

    # Calcula as percentagens orgânicas (Organic Data)
    organic_data = []
    colors = ["bg-blue-500", "bg-red-500", "bg-[#d4af37]"]
    
    idx = 0
    for label, count in format_counts.items():
        share = int((count / total_posts * 100)) if total_posts > 0 else 0
        organic_data.append({
            "label": label, 
            "value": str(count), 
            "growth": f"+{share}%" if share > 0 else "0%", # Simula o delta de crescimento visual
            "share": share, 
            "color": colors[idx % len(colors)]
        })
        idx += 1

    # Formatação limpa de visualizações globais
    str_total_views = f"{total_views / 1000000:.1f}M" if total_views > 1000000 else f"{total_views:,}".replace(",", ".")

    # Garante que pelo menos um log de status do sistema seja enviado se não houver críticas
    final_critiques = self_critique if self_critique else [{
        "client": "Sistema VRTICE", 
        "issue": "Estabilidade Operacional", 
        "impact": "Nenhum desvio crítico detetado no portfólio.", 
        "action": "Manter Tração Atual", 
        "status": "Alerta"
    }]

    return {
        "globalMetrics": {
            "contentProduced": str(total_posts),
            "totalViews": str_total_views,
            "managedAdSpend": "R$ --",
            "globalRoas": "--"
        },
        "organicData": organic_data,
        "selfCritique": final_critiques,
        "portfolioMatrix": portfolio_matrix
    }

# =====================================================================
# ROTA 2: DASHBOARD INDIVIDUAL (Visão Específica de um Cliente)
# =====================================================================
@router.get("/{tenant_id}/overview")
def get_dashboard_overview(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Motor Agregador Blindado para o painel de um cliente específico."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    username_limpo = clean_db_username(tenant.social_handle)

    # 1. KPIs E CRESCIMENTO (Proteção contra Zero)
    historico = db.query(ProfileHistory).filter(ProfileHistory.username == username_limpo).order_by(desc(ProfileHistory.date)).limit(2).all()
    followers = historico[0].followers if len(historico) > 0 else 0
    delta_followers = (followers - historico[1].followers) if len(historico) > 1 else 0

    # 2. POSTS E MÉTRICAS
    tracked_profile = db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(True)).first()
    if tracked_profile:
        username_limpo = clean_db_username(tracked_profile.username)
        
    posts_db = db.query(Post).filter(Post.username == username_limpo).order_by(desc(Post.published_at)).limit(20).all()    
    posts_data = []
    total_eng_rate = 0
    total_reach = 0
    total_saves = 0

    for p in posts_db:
        snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == p.shortcode).order_by(desc(PostSnapshot.date)).first()
        likes = (snap.likes or 0) if snap else 0
        comments = (snap.comments or 0) if snap else 0
        views = (snap.views or 0) if snap else 0
        
        eng_rate = round(((likes + comments) / followers * 100), 1) if followers > 0 else 0
        reach_est = views if views > 0 else (likes * 4) 
        saves_est = int(likes * 0.15) 

        total_eng_rate += eng_rate
        total_reach += reach_est
        total_saves += saves_est
        
        posts_data.append({
            "id": p.shortcode,
            "date": p.published_at.strftime("%Y-%m-%d"),
            "type": "Reels" if "Video" in p.media_type else "Carrossel" if "Sidecar" in p.media_type else "Foto",
            "hook": p.caption[:60].replace('\n', ' ') + "..." if p.caption else "Visual",
            "reach": reach_est,
            "engagement": eng_rate,
            "saves": saves_est,
            "status": "Viral" if eng_rate > 5 else "Estável" if eng_rate > 2 else "Baixo"
        })

    avg_engagement = round(total_eng_rate / len(posts_data), 1) if posts_data else 0

    # 3. A ARENA (Concorrentes e Ad Intel)
    competitors = db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(False)).all()
    arena_data = []
    arsenal_hooks = []
    
    for comp in competitors:
        comp_username_limpo = clean_db_username(comp.username)
        comp_hist = db.query(ProfileHistory).filter(ProfileHistory.username == comp_username_limpo).order_by(desc(ProfileHistory.date)).first()
        comp_followers = comp_hist.followers if comp_hist else 0  
        
        comp_posts = db.query(Post).filter(Post.username == comp_username_limpo).order_by(desc(Post.published_at)).limit(3).all()
        comp_eng_rate = 0
        
        if comp_posts:
            t_likes = 0
            for cp in comp_posts:
                cp_snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == cp.shortcode).order_by(desc(PostSnapshot.date)).first()
                if cp_snap:
                    t_likes += (cp_snap.likes or 0)
                    
            if comp_followers > 0:
                comp_eng_rate = round(((t_likes / len(comp_posts)) / comp_followers * 100), 1)
            else:
                comp_eng_rate = 1.5

        ads = db.query(CompetitorAd).filter(CompetitorAd.tracked_profile_id == comp.id).all()
        for ad in ads:
            arsenal_hooks.append({"hook": ad.hook_text, "source": comp.username})

        arena_data.append({
            "username": comp.username,
            "engagement": comp_eng_rate,
            "frequency": f"{len(comp_posts)}x detectados" if comp_posts else "Baixa Frequência",
        })

    # 4. RADAR TRÍPLICE E DORES
    insights = db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant.id).order_by(desc(SocialInsight.created_at)).limit(5).all()
    radar_data = [{"quote": ins.quote, "category": ins.category, "platform": ins.platform} for ins in insights]
    
    trends_db = db.query(TrendInsight).filter(TrendInsight.tenant_id == tenant.id).order_by(desc(TrendInsight.created_at)).limit(15).all()
    global_trends = [{"topic": t.topic, "category": t.category, "heat": t.heat, "url": t.source_url} for t in trends_db]

    proofs_db = db.query(AuthorityProof).filter(AuthorityProof.tenant_id == tenant.id).order_by(desc(AuthorityProof.created_at)).limit(15).all()
    authority_proofs = [{"title": p.title, "source": p.source_name, "url": p.source_url} for p in proofs_db]

    intervencao = "Dados estabilizados. Mantenha a cadência de publicações."
    if posts_data:
        melhor_post = max(posts_data, key=lambda x: x['engagement'])
        if melhor_post['engagement'] > 0:
            intervencao = f"Cálculo Tático: O formato '{melhor_post['type']}' gerou {melhor_post['engagement']}% de engajamento. Aloque recursos na replicação deste gancho visual."

    meta = (followers // 10000 + 1) * 10000 if followers > 0 else 10000

    return {
        "kpis": {
            "followers": followers,
            "delta_followers": delta_followers,
            "avg_engagement": avg_engagement,
            "total_reach": total_reach,
            "total_saves": total_saves
        },
        "gamification": {
            "current": followers, "target": meta,
            "remaining": meta - followers,
            "percent": round((followers / meta) * 100, 1) if meta > 0 else 0
        },
        "radar": radar_data,
        "posts": posts_data,
        "arena": arena_data,
        "intervencao": intervencao,
        "global_trends": global_trends,        
        "authority_proofs": authority_proofs,  
        "cmo_strategy": "Aguardando curadoria humana.",
        "arsenal": arsenal_hooks[:5]
    }

# =====================================================================
# ROTA 3: CONTROLE DE ESTRATÉGIA (Apply Adjustment)
# =====================================================================
@router.post("/{tenant_id}/apply-adjustment")
async def apply_route_adjustment(tenant_id: int, req: AdjustmentRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Registra uma intervenção estratégica manual do utilizador."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    print(f"🚀 [ESTRATÉGIA] Ajuste aplicado no {tenant.name}: Priorizar {req.format_priority} a {req.intensity}%")
    
    return {
        "status": "success",
        "message": f"Ajuste de rota aplicado: Prioridade total em {req.format_priority}.",
        "new_strategy_lock": True
    }


# =====================================================================
# ROTA 4 (P0.2 / P0.5): UNIT ECONOMICS, CUSTO POR WORKSPACE & SAÚDE
# =====================================================================
@router.get("/unit-economics")
def get_admin_unit_economics(
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retorna custo real por estudo, por workspace e margem estimada por plano (somente Staff)."""
    if (current_user.role or "").lower() not in {"admin", "analyst", "manager", "gestor"}:
        raise HTTPException(status_code=403, detail="Acesso restrito à equipe administrativa.")
    from modules.telemetry.cost_ledger import get_unit_economics_summary, get_worker_heartbeats
    from modules.prisma_engine.collectors.sources import DATA_GOVERNANCE_MATRIX, is_strict_commercial_mode

    return {
        "unit_economics": get_unit_economics_summary(db, days=days),
        "workers": get_worker_heartbeats(db),
        "data_governance": {
            "strict_commercial_mode": is_strict_commercial_mode(),
            "sources": DATA_GOVERNANCE_MATRIX,
        },
    }
