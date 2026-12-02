from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from database.connection import get_db
from api.dependencies import get_current_user
from database.models import Campaign, CampaignGoal, CampaignBriefing, CampaignBlueprint, CampaignAsset, Tenant, User
from api.schemas import (
    CampaignBriefingCreate, CampaignBriefingResponse,
    CampaignBlueprintResponse,
    CampaignAssetCreate, CampaignAssetUpdate, CampaignAssetResponse
)
from modules.campaign_engine.worker_campaign_architect import CampaignArchitectWorker
from modules.campaign_engine.forge_orchestrator import CampaignForgeOrchestrator

router = APIRouter(
    prefix="/api/campaign-architect",
    tags=["Campaign Architect (8-Figure Briefing & Engine)"]
)

@router.post("/{tenant_id}/briefing", response_model=CampaignBriefingResponse, status_code=status.HTTP_201_CREATED)
def create_or_save_campaign_briefing(
    tenant_id: int,
    payload: CampaignBriefingCreate,
    campaign_id: Optional[int] = Query(None, description="ID da campanha existente (se houver)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Passo 1 do Campaign Architect:
    Recebe o formulário profundo de 7 blocos (50+ campos) e persiste a inteligência
    nuclear da campanha e a oferta de 8 dígitos.
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    campaign_name = payload.campaign_name or f"Campanha {payload.offer_name} - {payload.funnel_model}"

    # 1. Se campaign_id for fornecido, atualiza; senão, cria uma nova Campaign
    if campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.tenant_id == tenant_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail=f"Campanha com ID {campaign_id} não encontrada.")
        campaign.name = campaign_name
        campaign.objective = payload.transformation_promise
        campaign.campaign_type = payload.funnel_model
        campaign.budget = payload.total_budget
        campaign.start_date = payload.warmup_start or payload.traffic_start
        campaign.end_date = payload.cart_close
    else:
        campaign = Campaign(
            tenant_id=tenant_id,
            name=campaign_name,
            objective=payload.transformation_promise,
            status="planejamento",
            campaign_type=payload.funnel_model,
            budget=payload.total_budget,
            start_date=payload.warmup_start or payload.traffic_start,
            end_date=payload.cart_close
        )
        db.add(campaign)
        db.flush()

    # 2. Sincroniza Metas Institucionais (CampaignGoal) se definidas no Briefing
    if payload.revenue_goal > 0:
        goal_rev = db.query(CampaignGoal).filter(
            CampaignGoal.campaign_id == campaign.id,
            CampaignGoal.metric_name == "Faturamento"
        ).first()
        if goal_rev:
            goal_rev.target_value = payload.revenue_goal
        else:
            db.add(CampaignGoal(
                campaign_id=campaign.id,
                metric_name="Faturamento",
                target_value=payload.revenue_goal,
                unit="BRL",
                deadline=payload.cart_close
            ))

    if payload.leads_goal > 0:
        goal_leads = db.query(CampaignGoal).filter(
            CampaignGoal.campaign_id == campaign.id,
            CampaignGoal.metric_name == "Leads"
        ).first()
        if goal_leads:
            goal_leads.target_value = float(payload.leads_goal)
        else:
            db.add(CampaignGoal(
                campaign_id=campaign.id,
                metric_name="Leads",
                target_value=float(payload.leads_goal),
                unit="QTD",
                deadline=payload.launch_event_date or payload.cart_open
            ))

    # 3. Cria ou Atualiza o CampaignBriefing
    briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == campaign.id).first()
    briefing_data = payload.model_dump()

    if briefing:
        for key, value in briefing_data.items():
            if hasattr(briefing, key):
                setattr(briefing, key, value)
        briefing.updated_at = datetime.now()
    else:
        briefing = CampaignBriefing(
            campaign_id=campaign.id,
            tenant_id=tenant_id,
            **briefing_data
        )
        db.add(briefing)

    db.commit()
    db.refresh(briefing)
    return briefing

@router.get("/{tenant_id}/briefing/{campaign_id}", response_model=CampaignBriefingResponse)
def get_campaign_briefing(
    tenant_id: int,
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Recupera o Briefing profundo de uma campanha específica."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    briefing = db.query(CampaignBriefing).filter(
        CampaignBriefing.campaign_id == campaign_id,
        CampaignBriefing.tenant_id == tenant_id
    ).first()

    if not briefing:
        raise HTTPException(status_code=404, detail="Briefing não encontrado para esta campanha.")

    return briefing

@router.get("/{tenant_id}/briefings", response_model=List[CampaignBriefingResponse])
def list_tenant_campaign_briefings(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todos os briefings de campanhas configurados para o Tenant."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    briefings = db.query(CampaignBriefing).filter(
        CampaignBriefing.tenant_id == tenant_id
    ).order_by(CampaignBriefing.id.desc()).all()

    return briefings

@router.put("/{tenant_id}/briefing/{campaign_id}", response_model=CampaignBriefingResponse)
def update_campaign_briefing(
    tenant_id: int,
    campaign_id: int,
    payload: CampaignBriefingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza o Briefing profundo de uma campanha existente."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    briefing = db.query(CampaignBriefing).filter(
        CampaignBriefing.campaign_id == campaign_id,
        CampaignBriefing.tenant_id == tenant_id
    ).first()

    if not briefing:
        raise HTTPException(status_code=404, detail="Briefing não encontrado para atualização.")

    briefing_data = payload.model_dump()
    for key, value in briefing_data.items():
        if hasattr(briefing, key):
            setattr(briefing, key, value)
    
    briefing.updated_at = datetime.now()

    # Atualiza também a Campaign associada
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if campaign:
        if payload.campaign_name:
            campaign.name = payload.campaign_name
        campaign.objective = payload.transformation_promise
        campaign.campaign_type = payload.funnel_model
        campaign.budget = payload.total_budget
        campaign.start_date = payload.warmup_start or payload.traffic_start
        campaign.end_date = payload.cart_close

    db.commit()
    db.refresh(briefing)
    return briefing

# =========================================================================
# PASSO 2: ARQUITETURA DO BLUEPRINT (Big Idea, Funil e Asset Manifest)
# =========================================================================

@router.post("/{tenant_id}/blueprint/{campaign_id}/generate", response_model=CampaignBlueprintResponse)
def generate_campaign_blueprint(
    tenant_id: int,
    campaign_id: int,
    background_tasks: BackgroundTasks,
    run_in_background: bool = Query(False, description="Se True, executa via fila de tarefas assíncronas"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Passo 2 do Campaign Architect:
    Aciona o Worker de IA para sintetizar a Big Idea, estruturar o Funnel Blueprint
    e forjar o Asset Manifest completo com matching de scripts do Vault.
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.tenant_id == tenant_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campanha não encontrada.")

    briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == campaign_id).first()
    if not briefing:
        raise HTTPException(status_code=400, detail="A campanha ainda não possui um Briefing preenchido. Execute o Passo 1 primeiro.")

    worker = CampaignArchitectWorker()

    if run_in_background:
        def run_worker_task(c_id: int):
            task_worker = CampaignArchitectWorker()
            task_worker.generate_blueprint(c_id)

        background_tasks.add_task(run_worker_task, campaign_id)
        # Retorna o blueprint existente se houver, ou cria placeholder
        bp = db.query(CampaignBlueprint).filter(CampaignBlueprint.campaign_id == campaign_id).first()
        if not bp:
            bp = CampaignBlueprint(
                campaign_id=campaign_id,
                tenant_id=tenant_id,
                generation_status="generating",
                ai_model_used=worker.model_name
            )
            db.add(bp)
            db.commit()
            db.refresh(bp)
        return bp
    else:
        try:
            blueprint = worker.generate_blueprint(campaign_id, db=db)
            return blueprint
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Falha na geração do Blueprint de Campanha: {str(e)}")

@router.get("/{tenant_id}/blueprint/{campaign_id}", response_model=CampaignBlueprintResponse)
def get_campaign_blueprint(
    tenant_id: int,
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Recupera o Blueprint completo gerado para a Campanha (Big Idea, Funil e Assets)."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    blueprint = db.query(CampaignBlueprint).filter(
        CampaignBlueprint.campaign_id == campaign_id,
        CampaignBlueprint.tenant_id == tenant_id
    ).first()

    if not blueprint:
        raise HTTPException(status_code=404, detail="Blueprint ainda não gerado para esta campanha.")

    return blueprint

# =========================================================================
# PASSO 3: GESTÃO E MATERIALIZAÇÃO DE ATIVOS (CampaignAsset Polimórfico)
# =========================================================================

@router.post("/{tenant_id}/campaigns/{campaign_id}/assets/sync", response_model=List[CampaignAssetResponse])
def sync_blueprint_assets(
    tenant_id: int,
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Passo 3 do Campaign Architect:
    Lê o Asset Manifest do Blueprint da campanha e materializa os registros
    na tabela polimórfica `campaign_assets` com status='draft', preparando os slots para o Passo 4.
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    blueprint = db.query(CampaignBlueprint).filter(
        CampaignBlueprint.campaign_id == campaign_id,
        CampaignBlueprint.tenant_id == tenant_id
    ).first()

    if not blueprint or not blueprint.asset_manifest:
        raise HTTPException(status_code=400, detail="Blueprint ou Asset Manifest não encontrado para sincronização. Execute o Passo 2 primeiro.")

    existing_assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign_id).all()
    existing_names = {a.asset_name: a for a in existing_assets}

    synced_assets = []
    for item in blueprint.asset_manifest:
        name = item.get("asset_name")
        if name in existing_names:
            # Já existe, atualiza metadados sem sobrescrever content gerado
            asset = existing_names[name]
            asset.asset_type = item.get("asset_type", asset.asset_type)
            asset.funnel_stage = item.get("funnel_stage", asset.funnel_stage)
            asset.awareness_level = item.get("awareness_level", asset.awareness_level)
            asset.intent_tags = item.get("intent_tags", asset.intent_tags)
            asset.priority = item.get("priority", asset.priority)
            asset.copy_brief = item.get("copy_brief", asset.copy_brief)
            asset.reference_script_ids = item.get("reference_script_ids", asset.reference_script_ids)
            synced_assets.append(asset)
        else:
            # Cria novo slot de ativo
            new_asset = CampaignAsset(
                campaign_id=campaign_id,
                tenant_id=tenant_id,
                asset_type=item.get("asset_type", "ad_creative_video"),
                asset_name=name,
                funnel_stage=item.get("funnel_stage", "Topo de Funil"),
                awareness_level=item.get("awareness_level", "FUNNEL_UNAWARE"),
                intent_tags=item.get("intent_tags", []),
                priority=item.get("priority", "high"),
                content={},
                copy_brief=item.get("copy_brief"),
                reference_script_ids=item.get("reference_script_ids", []),
                status="draft"
            )
            db.add(new_asset)
            synced_assets.append(new_asset)

    db.commit()
    for a in synced_assets:
        db.refresh(a)

    return synced_assets

@router.get("/{tenant_id}/campaigns/{campaign_id}/assets", response_model=List[CampaignAssetResponse])
def list_campaign_assets(
    tenant_id: int,
    campaign_id: int,
    status: Optional[str] = Query(None, description="Filtra por status: draft, generating, review, approved, published"),
    asset_type: Optional[str] = Query(None, description="Filtra por tipo de peça"),
    funnel_stage: Optional[str] = Query(None, description="Filtra por etapa do funil"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todos os ativos (peças) de uma campanha com filtros opcionais."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    query = db.query(CampaignAsset).filter(
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.tenant_id == tenant_id
    )

    if status:
        query = query.filter(CampaignAsset.status == status)
    if asset_type:
        query = query.filter(CampaignAsset.asset_type == asset_type)
    if funnel_stage:
        query = query.filter(CampaignAsset.funnel_stage == funnel_stage)

    return query.order_by(CampaignAsset.id.asc()).all()

@router.get("/{tenant_id}/campaigns/{campaign_id}/assets/{asset_id}", response_model=CampaignAssetResponse)
def get_campaign_asset(
    tenant_id: int,
    campaign_id: int,
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Recupera os detalhes de um ativo específico da campanha."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    asset = db.query(CampaignAsset).filter(
        CampaignAsset.id == asset_id,
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.tenant_id == tenant_id
    ).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")

    return asset

@router.put("/{tenant_id}/campaigns/{campaign_id}/assets/{asset_id}", response_model=CampaignAssetResponse)
def update_campaign_asset(
    tenant_id: int,
    campaign_id: int,
    asset_id: int,
    payload: CampaignAssetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza o conteúdo, status ou copy_brief de um ativo (revisão humana ou refinamento de IA)."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    asset = db.query(CampaignAsset).filter(
        CampaignAsset.id == asset_id,
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.tenant_id == tenant_id
    ).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(asset, key, value)

    asset.updated_at = datetime.now()
    db.commit()
    db.refresh(asset)
    return asset

# =========================================================================
# PASSO 4: FORJA ESPECIALIZADA DE CÓPIAS (Campaign Forge Engine)
# =========================================================================

@router.post("/{tenant_id}/campaigns/{campaign_id}/assets/{asset_id}/forge", response_model=CampaignAssetResponse)
def forge_single_campaign_asset(
    tenant_id: int,
    campaign_id: int,
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Passo 4 do Campaign Architect (Unitário):
    Forja o conteúdo completo da peça usando o sub-worker especializado para o tipo de ativo,
    aplicando as 6 regras de ouro anti-clichê e o Dossiê da Marca.
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    asset = db.query(CampaignAsset).filter(
        CampaignAsset.id == asset_id,
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.tenant_id == tenant_id
    ).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")

    orchestrator = CampaignForgeOrchestrator()
    try:
        updated_asset = orchestrator.forge_single_asset(asset_id=asset.id, db=db)
        return updated_asset
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Falha ao forjar ativo {asset_id}: {str(e)}")

@router.post("/{tenant_id}/campaigns/{campaign_id}/forge-all")
def forge_all_campaign_assets(
    tenant_id: int,
    campaign_id: int,
    background_tasks: BackgroundTasks,
    only_drafts: bool = Query(True, description="Se True, forja apenas peças no status 'draft'"),
    run_in_background: bool = Query(True, description="Executa o lote em background"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Passo 4 do Campaign Architect (Lote):
    Forja todos os ativos planejados da campanha em segundo plano ou síncrono.
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.tenant_id == tenant_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campanha não encontrada.")

    orchestrator = CampaignForgeOrchestrator()

    if run_in_background:
        def bg_task_forge(c_id: int, drafts_only: bool):
            orch = CampaignForgeOrchestrator()
            orch.forge_all_campaign_assets(campaign_id=c_id, only_drafts=drafts_only)

        background_tasks.add_task(bg_task_forge, campaign_id, only_drafts)
        return {
            "message": "Forja em massa de ativos iniciada com sucesso em segundo plano.",
            "campaign_id": campaign_id,
            "only_drafts": only_drafts
        }
    else:
        forged = orchestrator.forge_all_campaign_assets(campaign_id=campaign_id, only_drafts=only_drafts, db=db)
        return {
            "message": f"Forja concluída com sucesso. {len(forged)} ativos gerados.",
            "campaign_id": campaign_id,
            "forged_count": len(forged)
        }

@router.get("/{tenant_id}/campaigns/{campaign_id}/forge-progress")
def get_campaign_forge_progress(
    tenant_id: int,
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retorna o progresso detalhado de redação de ativos da campanha."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    orchestrator = CampaignForgeOrchestrator()
    progress = orchestrator.get_campaign_progress(campaign_id=campaign_id, db=db)
    return progress



