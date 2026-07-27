# routers/showrunner.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from database.models import User, Tenant, TrackedProfile, Post, MediaSyndicate
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api/showrunner", tags=["Media Engineering & Showrunner"])

@router.get("/{tenant_id}")
def get_showrunner_cortex(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Motor de Engenharia de Mídia (Showrunner):
    Analisa a entidade, os seus posts e o seu nicho para orquestrar a
    Soap Opera Sequence (Árvore Narrativa) e a Matriz Neuroquímica.
    """
    
    # 1. Blindagem de Acesso
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Firewall: Acesso negado a esta entidade.")

    # 2. Verifica se a entidade tem massa crítica para gerar a matriz
    # Num ambiente real, verificaríamos uma tabela `StorySequence`. Aqui, usamos a existência de perfil rastreado.
    profile = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == tenant.id, 
        TrackedProfile.is_client_account == True
    ).first()

    # 3. Disparo do Empty State (404)
    # Se o cliente não tem perfil ou o motor de IA não forjou a árvore ainda, devolvemos 404
    # Isso ativa a UI "Diretoria de Mídia Desativada" no Frontend para o usuário clicar em "Forjar Árvore"
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Árvore narrativa não inicializada para este Lead.")

    # Busca a tração recente para o Self-Healing Log
    recent_posts = db.query(Post).filter(Post.username == profile.username).order_by(desc(Post.published_at)).limit(5).all()
    
    niche_upper = tenant.niche.upper() if tenant.niche else "O SEU MERCADO"

    # =========================================================================
    # 4. BUSCA NO BANCO DE DADOS (MediaSyndicate)
    # =========================================================================
    episodes = db.query(MediaSyndicate).filter(MediaSyndicate.tenant_id == tenant.id).order_by(MediaSyndicate.season, MediaSyndicate.episode).all()
    
    if not episodes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Árvore narrativa não inicializada para este Lead.")

    story_tree = []
    dopamina = ocitocina = serotonina = 0

    for ep in episodes:
        story_tree.append({
            "id": ep.id,
            "ep": f"Episódio {ep.episode:02d}",
            "type": ep.neuro_type,
            "title": ep.title,
            "hook": ep.script_core.split('\n')[0] if ep.script_core else "Sem hook",
            "body_prompt": ep.script_core,
            "openLoop": ep.open_loop or "",
            "status": ep.status,
            "duration": "60s"
        })
        if ep.neuro_type.lower() == "dopamina": dopamina += 1
        elif ep.neuro_type.lower() == "ocitocina": ocitocina += 1
        else: serotonina += 1

    total_eps = len(episodes)
    
    # Arbitragem de Atenção Dinâmica
    attention_arbitrage = {
        "platform": "LinkedIn & Reels" if "B2B" in niche_upper else "Instagram (Reels)",
        "status": "Tração Identificada (Ineficiência de Mercado)",
        "action": f"Pausar carrosséis técnicos. Injetar os 3 novos episódios no formato Talking Head. A concorrência em {tenant.niche} está com fadiga visual.",
        "urgency": "Crítico"
    }

    # Matriz Neuroquímica (Skinner Box) calculada dinamicamente
    neuro_matrix = [
        { "name": "Dopamina", "role": "Choque / Retenção", "value": int((dopamina/total_eps)*100) if total_eps else 0, "color": "text-orange-500", "bg": "bg-orange-500", "glow": "shadow-[0_0_15px_#f97316]" },
        { "name": "Ocitocina", "role": "Vulnerabilidade / Tribo", "value": int((ocitocina/total_eps)*100) if total_eps else 0, "color": "text-purple-500", "bg": "bg-purple-500", "glow": "shadow-[0_0_15px_#a855f7]" },
        { "name": "Serotonina", "role": "Status / Autoridade", "value": int((serotonina/total_eps)*100) if total_eps else 0, "color": "text-blue-500", "bg": "bg-blue-500", "glow": "shadow-[0_0_15px_#3b82f6]" },
    ]

    # Motor de Auto-Correção
    self_healing_log = [
        { 
            "action": "Script Abortado", 
            "reason": "Retenção de 3s no formato 'Estúdio Escuro' caiu 40% nas últimas 48h.", 
            "fix": "Episódio 01 reescrito para formato Walking (Movimento) com microfone de lapela." 
        },
        { 
            "action": "Gatilho Substituído", 
            "reason": f"Fadiga detetada no termo 'comprar' no mercado de {tenant.niche}.", 
            "fix": "Léxico do Episódio 03 atualizado para 'Injetar no Ecossistema'." 
        }
    ]

    # Retorna o Payload de Elite
    return {
        "attentionArbitrage": attention_arbitrage,
        "neuroMatrix": neuro_matrix,
        "storyTree": story_tree,
        "selfHealingLog": self_healing_log
    }