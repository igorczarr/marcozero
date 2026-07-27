# routers/copy_chief.py
import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import text

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from api.schemas import CopyGenerationRequest, CopyTrackingRequest
from database.connection import SessionLocal
from database.models import User, Tenant

# O Cérebro do Copy Chief e o Córtex de Memória
from modules.generation.copy_chief.chief_orchestrator import CopyChiefOrchestrator
from modules.generation.copy_chief.memory_cortex import MemoryCortex

router = APIRouter(prefix="/api/copy-chief", tags=["Copy Chief & Generation"])

# =====================================================================
# ROTA 1: TIRO ASSÍNCRONO (Delega a missão ao Worker)
# =====================================================================
@router.post("/generate/{tenant_id}")
def generate_copy_asset_async(
    tenant_id: int,
    req: CopyGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Rota de Tiro Assíncrono. Não bloqueia o servidor principal.
    Delega a missão pesada ao Copy Chief em Background e devolve um Ticket (Task ID).
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    # 1. Gera o Ticket da Fila
    task_id = str(uuid.uuid4())
    
    # 2. Registra a tarefa no banco como "pending" (Proteção Transacional)
    try:
        db.execute(
            text("INSERT INTO async_tasks (id, tenant_id, task_type, status) VALUES (:id, :t_id, :type, 'pending')"),
            {"id": task_id, "t_id": tenant.id, "type": req.request_type}
        )
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro crítico ao registrar tarefa na fila: {e}")

    # =====================================================================
    # 3. O TRABALHADOR DE FUNDO (Ghost Worker)
    # =====================================================================
    def process_copy_task(t_id: int, r_type: str, brief: str, params: dict, tsk_uuid: str):
        # Abre uma NOVA sessão de banco isolada para não travar o loop principal do FastAPI
        db_bg = SessionLocal() 
        try:
            # Atualiza para 'processing'
            db_bg.execute(text("UPDATE async_tasks SET status='processing' WHERE id=:id"), {"id": tsk_uuid})
            db_bg.commit()

            print(f"⚙️ [COPY CHIEF] Iniciando forja da peça para Task ID: {tsk_uuid}...")

            # Aciona o motor pesado
            chief = CopyChiefOrchestrator(db_session=db_bg)
            result = chief.execute_request(
                tenant_id=t_id,
                request_type=r_type,
                brief=brief,
                parameters=params
            )

            # Salva o resultado
            if result.get("status") == "success":
                print(f"✅ [COPY CHIEF] Peça forjada com sucesso. Salvando Task: {tsk_uuid}")
                db_bg.execute(
                    text("UPDATE async_tasks SET status='completed', result_data=:res WHERE id=:id"),
                    {"res": json.dumps(result), "id": tsk_uuid}
                )
            else:
                error_msg = result.get("message", "Erro fatal na geração da IA.")
                print(f"❌ [COPY CHIEF] Falha na geração. Task: {tsk_uuid} | Erro: {error_msg}")
                db_bg.execute(
                    text("UPDATE async_tasks SET status='failed', error_message=:err WHERE id=:id"),
                    {"err": error_msg, "id": tsk_uuid}
                )
            db_bg.commit()
            
        except Exception as e:
            db_bg.execute(
                text("UPDATE async_tasks SET status='failed', error_message=:err WHERE id=:id"),
                {"err": str(e), "id": tsk_uuid}
            )
            db_bg.commit()
            print(f"💥 [WORKER CRASH] Erro na geração da Task {tsk_uuid}: {e}")
        finally:
            db_bg.close() # GARANTIA: Fecha a conexão isolada para evitar vazamento (Memory Leak)

    # 4. Despacha o trabalhador sem prender a resposta HTTP (Assíncrono real)
    background_tasks.add_task(process_copy_task, tenant.id, req.request_type, req.brief, req.parameters, task_id)

    # 5. Responde instantaneamente ao Frontend
    return {
        "status": "accepted",
        "task_id": task_id,
        "message": "Ordem de serviço aceita. O Copy Chief está a forjar a peça nos bastidores."
    }

# =====================================================================
# ROTA 2: POLLING DO FRONTEND (Verifica o Status da Fila)
# =====================================================================
@router.get("/status/{task_id}")
def check_generation_status(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    O Frontend faz "Polling" nesta rota a cada 3 ou 5 segundos.
    Quando retornar 'completed', puxa os dados e exibe na tela.
    """
    res = db.execute(text("SELECT status, result_data, error_message FROM async_tasks WHERE id=:id"), {"id": task_id}).fetchone()
    
    if not res:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada no banco de dados.")

    status, result_data, error_message = res
    
    if status == "completed":
        try:
            data = json.loads(result_data)
        except json.JSONDecodeError:
            data = {"error": "JSONDecodeError: o resultado não é um JSON válido."}
        return {"status": status, "data": data}
    elif status == "failed":
        return {"status": status, "error": error_message}
    else:
        # Se for 'pending' ou 'processing', avisamos para o FrontEnd continuar à espera silenciosamente
        return {"status": status} 

# =====================================================================
# ROTA 3: TELEMETRIA (Córtex de Memória)
# =====================================================================
@router.post("/track/{log_id}")
def track_copy_asset(
    log_id: int,
    req: CopyTrackingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Rota do Córtex de Memória. 
    Acopla um rastreador (URL externa) a uma peça de copy previamente gerada para retroalimentar a memória.
    """
    memory = MemoryCortex(db_session=db)
    sucesso = memory.attach_telemetry_tracker(log_id=log_id, external_url=req.external_url)
    
    if sucesso:
        return {"status": "success", "message": f"Telemetria ativada. Orion está agora vigiando o ativo: {req.external_url}"}
    else:
        raise HTTPException(status_code=404, detail="Log ID não encontrado ou falha de registro interno.")