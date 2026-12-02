from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional

from database.connection import get_db
from database.models import ContentScript, AudienceIntel, ContentPlan, ContentPiece, Tenant

# Schemas a importar (criaremos logo em seguida)
from api.schemas import (
    ContentScriptResponse, 
    AudienceIntelResponse, 
    ContentPlanResponse, 
    ContentPieceResponse,
    ContentPlanCreateRequest
)

# Workers
from modules.content_forge.script_engine import ScriptForgeEngine
from modules.content_forge.worker_persona_deep_dive import PersonaDeepDiveWorker
from modules.content_forge.worker_trending_radar import ContentTrendingRadar
from modules.content_forge.content_strategist import ContentStrategist
from modules.content_forge.piece_craftsman import ContentPieceCraftsman
from modules.content_forge.pdf_exporter import ContentPlanPDFExporter

router = APIRouter(
    prefix="/api/content-forge",
    tags=["Content Forge"]
)

# --- FASE 1: SCRIPT ENGINE ---

@router.post("/scripts/generate/{tenant_id}")
def generate_scripts_from_pending(tenant_id: int, limit: int = 20, background_tasks: BackgroundTasks = None):
    def run_engine():
        engine = ScriptForgeEngine()
        engine.process_all_pending(tenant_id, limit)
        engine.fechar_conexao()
        
    background_tasks.add_task(run_engine)
    return {"message": f"Processamento de até {limit} autópsias pendentes iniciado em background."}

@router.get("/scripts/{tenant_id}", response_model=List[ContentScriptResponse])
def list_scripts_vault(tenant_id: int, db: Session = Depends(get_db)):
    scripts = db.query(ContentScript).filter(ContentScript.tenant_id == tenant_id).order_by(ContentScript.id.desc()).all()
    return scripts

# --- FASE 2: INTELIGÊNCIA DE AUDIÊNCIA ---

@router.post("/audience/{tenant_id}/deep-dive")
def trigger_persona_deep_dive(tenant_id: int, background_tasks: BackgroundTasks):
    def run_deep_dive():
        worker = PersonaDeepDiveWorker()
        worker.deep_dive(tenant_id)
        worker.fechar_conexao()
        
    background_tasks.add_task(run_deep_dive)
    return {"message": "Mergulho profundo na persona iniciado em background."}

@router.post("/audience/{tenant_id}/trending")
def trigger_trending_radar(tenant_id: int, background_tasks: BackgroundTasks):
    def run_radar():
        worker = ContentTrendingRadar()
        worker.scan_all_fronts(tenant_id)
        worker.fechar_conexao()
        
    background_tasks.add_task(run_radar)
    return {"message": "Radar de cultura iniciado em background."}

@router.get("/audience/{tenant_id}", response_model=List[AudienceIntelResponse])
def list_audience_intel(tenant_id: int, db: Session = Depends(get_db)):
    intel = db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id).order_by(AudienceIntel.id.desc()).all()
    return intel

# --- FASE 3: ESTRATEGISTA DE CONTEÚDO ---

@router.post("/plan/{tenant_id}")
def generate_content_plan(tenant_id: int, request: ContentPlanCreateRequest, background_tasks: BackgroundTasks):
    def run_strategist():
        strategist = ContentStrategist()
        strategist.build_content_plan(tenant_id, request.period_type, request.period_label)
        strategist.fechar_conexao()
        
    background_tasks.add_task(run_strategist)
    return {"message": f"Construção do plano {request.period_label} iniciada em background."}

@router.get("/plan/{tenant_id}", response_model=List[ContentPlanResponse])
def list_content_plans(tenant_id: int, db: Session = Depends(get_db)):
    plans = db.query(ContentPlan).filter(ContentPlan.tenant_id == tenant_id).order_by(ContentPlan.id.desc()).all()
    return plans

# --- FASE 4: CRAFTSMAN (PEÇAS) ---

@router.post("/pieces/{plan_id}/generate")
def generate_pieces_for_plan(plan_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    plan = db.query(ContentPlan).filter(ContentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
        
    tenant_id = plan.tenant_id
    
    def run_craftsman():
        craftsman = ContentPieceCraftsman()
        craftsman.craft_full_month(tenant_id, plan_id)
        craftsman.fechar_conexao()
        
    background_tasks.add_task(run_craftsman)
    return {"message": "Geração em massa de peças iniciada em background."}

@router.get("/pieces/{plan_id}", response_model=List[ContentPieceResponse])
def list_pieces(plan_id: int, db: Session = Depends(get_db)):
    pieces = db.query(ContentPiece).filter(ContentPiece.plan_id == plan_id).order_by(ContentPiece.id.asc()).all()
    return pieces

# --- FASE 5: EXPORTAÇÃO E MÉTRICAS ---

@router.get("/export/{plan_id}/pdf")
def export_plan_pdf(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(ContentPlan).filter(ContentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
        
    exporter = ContentPlanPDFExporter()
    pdf_path = exporter.export_monthly_plan(plan.tenant_id, plan_id)
    exporter.fechar_conexao()
    
    if not pdf_path:
        raise HTTPException(status_code=500, detail="Erro ao gerar PDF.")
        
    return {"message": "PDF gerado com sucesso.", "path": pdf_path}

@router.post("/pieces/{piece_id}/metrics")
def update_piece_metrics(piece_id: int, views: int, likes: int, saves: int, comments: int, db: Session = Depends(get_db)):
    piece = db.query(ContentPiece).filter(ContentPiece.id == piece_id).first()
    if not piece:
        raise HTTPException(status_code=404, detail="Peça não encontrada.")
        
    piece.actual_views = views
    piece.actual_likes = likes
    piece.actual_saves = saves
    piece.actual_comments = comments
    
    db.commit()
    return {"message": "Métricas atualizadas com sucesso."}
