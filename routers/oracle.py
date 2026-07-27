# routers/oracle.py
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from api.utils import clean_db_username
from database.models import User, Tenant, TrackedProfile, ProfileHistory, Post, PostSnapshot

router = APIRouter(prefix="/api/oracle", tags=["Oracle & Predictions"])

@router.get("/{tenant_id}")
def get_oracle_predictions(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Motor Preditivo Conservador (Oráculo 2.0): 
    Aplica Regressão Linear sobre o histórico de base para calcular 
    tendência (slope) e prever desgaste (fatigue) ou crescimento.
    """
    # 1. Barreira de Acesso e Verificação de Identidade
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado no Córtex.")

    profile = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == tenant.id, 
        TrackedProfile.is_client_account == True
    ).first()
    
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nenhum perfil monitorizado associado a este cliente.")

    username_limpo = clean_db_username(profile.username)
    
    # =====================================================================
    # 1. REGRESSÃO LINEAR PARA PREVISÃO DE CRESCIMENTO (Fator Conservador)
    # =====================================================================
    historico = db.query(ProfileHistory).filter(ProfileHistory.username == username_limpo).order_by(ProfileHistory.date).all()
    
    predicted_growth = 0
    audience_quality = "Fria/Estagnada"
    
    if len(historico) > 2:
        # x = dias (índice), y = seguidores
        n = len(historico)
        x_vals = list(range(n))
        y_vals = [h.followers for h in historico]
        
        x_mean = sum(x_vals) / n
        y_mean = sum(y_vals) / n
        
        # Calcula a inclinação (beta_1)
        numerador = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_vals, y_vals))
        denominador = sum((x - x_mean)**2 for x in x_vals)
        
        beta_1 = numerador / denominador if denominador != 0 else 0
        
        # Projeção para os próximos 30 dias com Fator de Amortecimento Conservador (80%)
        predicted_growth = int((beta_1 * 30) * 0.8)
        
        # Classificação baseada na taxa de ganho diário
        if beta_1 > 10: audience_quality = "Em Escala"
        elif beta_1 > 0: audience_quality = "Aquecida"
        else: audience_quality = "Fria/Estagnada"
        
    # =====================================================================
    # 2. ANÁLISE DE FADIGA DE FORMATO (Regressão de Engajamento)
    # =====================================================================
    posts_db = db.query(Post).filter(Post.username == username_limpo).order_by(desc(Post.published_at)).limit(30).all()
    
    format_stats = defaultdict(lambda: {'x': [], 'y': []})
    
    # Inverte para ordem cronológica (do mais antigo pro mais novo)
    posts_db.reverse()
    
    for i, p in enumerate(posts_db):
        snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == p.shortcode).order_by(desc(PostSnapshot.date)).first()
        likes = (snap.likes or 0) if snap else 0
        
        formato = "Reels" if "Video" in p.media_type else "Carrossel" if "Sidecar" in p.media_type else "Foto"
        format_stats[formato]['x'].append(i)
        format_stats[formato]['y'].append(likes)

    fatigue_data = []
    best_format = "N/A"
    highest_growth = -999

    # Garante que os 3 formatos base existem sempre na resposta para não quebrar o Dropdown do Frontend
    base_formats = ["Reels", "Carrossel", "Foto"]

    for fmt in base_formats:
        data = format_stats.get(fmt, {'x': [], 'y': []})
        n_fmt = len(data['x'])
        
        if n_fmt > 2: # Exige pelo menos 3 posts do formato para gerar estatística fiável
            x_vals = data['x']
            y_vals = data['y']
            x_mean = sum(x_vals) / n_fmt
            y_mean = sum(y_vals) / n_fmt
            
            num = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_vals, y_vals))
            den = sum((x - x_mean)**2 for x in x_vals)
            slope = num / den if den != 0 else 0
            
            # Transformando a inclinação em uma Taxa de Crescimento (%)
            growth = (slope / y_mean * 100) if y_mean > 0 else 0
            
            if growth > highest_growth:
                highest_growth = growth
                best_format = fmt
            
            status = "Em Ascensão" if growth > 5 else "Estagnado" if growth > -5 else "Fadiga Alta"
            forecast = f"+{int(growth)}% Tração" if growth > 0 else f"{int(growth)}% Tração"
            rec = "Dobrar frequência" if growth > 5 else "Manter monitoramento" if growth > -5 else "Pausar formato"
            
            fatigue_data.append({
                "id": fmt.lower(),
                "format": fmt,
                "status": status,
                "forecast": forecast,
                "recommendation": rec,
                "growth": round(growth, 1)
            })
        else:
            # Fallback elegante (Impede o mismatch do React State)
            fatigue_data.append({
                "id": fmt.lower(),
                "format": fmt,
                "status": "Calibrando",
                "forecast": "0% Tração",
                "recommendation": "Requer volume (+3 posts)",
                "growth": 0.0
            })

    # Define formato padrão de segurança caso a conta seja inteiramente nova
    if best_format == "N/A":
        best_format = "Aguardando Amostras"

    # =====================================================================
    # 3. HEATMAP DE HORÁRIOS (Matriz Cronológica de Oportunidade)
    # =====================================================================
    # Inicializa todos os dias para garantir que a tabela CSS do Frontend seja preenchida perfeitamente
    heatmap = {
        "Seg": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Ter": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Qua": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Qui": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Sex": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Sáb": {"Manhã": 5, "Tarde": 5, "Noite": 5},
        "Dom": {"Manhã": 5, "Tarde": 5, "Noite": 5}
    }
    
    dias_map = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    
    for p in posts_db:
        snap = db.query(PostSnapshot).filter(PostSnapshot.post_shortcode == p.shortcode).order_by(desc(PostSnapshot.date)).first()
        likes = (snap.likes or 0) if snap else 0
        
        dia = dias_map[p.published_at.weekday()]
        hora = p.published_at.hour
        periodo = "Manhã" if hora < 12 else "Tarde" if hora < 18 else "Noite"
        
        # Adiciona calor dinâmico (com cap de 95 para manter a harmonia das cores no Frontend)
        heatmap[dia][periodo] = min(heatmap[dia][periodo] + (likes / 10), 95)

    return {
        "metrics": {
            "predicted_growth": f"+{predicted_growth}" if predicted_growth >= 0 else str(predicted_growth),
            "fatigue_risk": "Alto" if highest_growth < 0 and highest_growth != -999 else "Baixo",
            "best_format": best_format,
            "audience_quality": audience_quality
        },
        "fatigue": fatigue_data,
        "heatmap": heatmap
    }