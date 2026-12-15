# routers/tenants.py
import os
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError, ProgrammingError, IntegrityError

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from api.schemas import ExternalBriefingSubmit, TenantCreate, TenantUpdate
from api.utils import clean_db_username, generate_initials
from database.models import User, Tenant, TrackedProfile, Persona, ClientBriefing

# Carregamento de Chaves para o Motor de Background
APIFY_TOKEN = os.getenv("APIFY_TOKEN")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
GEMINI_KEY_SOCIOLOGO = os.getenv("GEMINI_KEY_SOCIOLOGO")
GEMINI_KEY_ESPIAO = os.getenv("GEMINI_KEY_ESPIAO")

router = APIRouter(prefix="/api", tags=["Tenants & Onboarding"])

# =====================================================================
# ROTA 1: FRONTEND INTERNO (Painel Orion) - Listar Clientes
# =====================================================================
@router.get("/tenants")
def list_clients(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Devolve todos os clientes da agência de forma blindada, injetando as iniciais para a UI."""
    try:
        tenants = db.query(Tenant).filter(Tenant.owner_id == current_user.id).all()
        
        response_list = []
        for t in tenants:
            tenant_dict = {
                "id": t.id,
                "name": t.name,
                "niche": t.niche,
                "social_handle": t.social_handle,
                # 🚀 INJEÇÃO: Gera o avatar 'VR' ou 'CL' dinamicamente para o Frontend
                "initials": generate_initials(t.name)
            }
            response_list.append(tenant_dict)
            
        return response_list
    except Exception as e:
        print(f"❌ [CRÍTICO] Erro interno ao buscar clientes: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Falha ao contactar o Data Lake.")

# =====================================================================
# ROTA 2: FRONTEND EXTERNO (Site VRTICE) - Receber Formulário de Lead
# =====================================================================
@router.post("/strategy/briefing/submit")
def receive_external_briefing(payload: ExternalBriefingSubmit, db: Session = Depends(get_db)):
    """O Cofre de Leads: Recebe o formulário externo e cria um 'Pré-Projeto'."""
    try:
        # 1. Garante que existe um "Dono" para o projeto no banco de dados (Fallback para rotas públicas)
        admin = db.query(User).first()
        if not admin:
            admin = User(email="admin@vrtice.com.br", hashed_password="fallback", role="admin")
            db.add(admin)
            db.commit()
            db.refresh(admin)
            
        owner_id = admin.id

        # 2. Limpeza do Instagram
        clean_ig = clean_db_username(payload.Instagram)
        
        # 3. Cria o "Pré-Projeto" (Identificado como LEAD)
        new_tenant = Tenant(
            owner_id=owner_id,
            name=f"[LEAD] {payload.Nome}", 
            social_handle=clean_ig,
            niche=payload.Profissao
        )
        db.add(new_tenant)
        db.flush() 

        # 4. Salva o Briefing APENAS no Cofre Principal (raw_data)
        new_briefing = ClientBriefing(
            tenant_id=new_tenant.id,
            raw_data=payload.model_dump(by_alias=True)
        )
        db.add(new_briefing)

        # 5. Adiciona ao radar (Scout) silenciosamente
        db.add(TrackedProfile(tenant_id=new_tenant.id, username=clean_ig, niche=payload.Profissao, is_client_account=True))

        db.commit()
        print(f"🎯 [NOVO LEAD] Mapeamento recebido de: {payload.Nome} ({payload.Email}).")

        return {"status": "success", "message": "Mapeamento recebido com sucesso!"}

    except Exception as e:
        db.rollback()
        print(f"❌ [ERRO ONBOARDING] Falha no Banco de Dados: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =====================================================================
# ROTA 3: FRONTEND INTERNO - Criação de Cliente & Ignição Robótica
# =====================================================================
@router.post("/tenants")
def add_new_client(
    data: TenantCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Recebe os dados do Modal '+ Novo' do frontend e constrói o ecossistema do cliente."""
    clean_client_handle = clean_db_username(data.social_handle)
    new_tenant = None

    try:
        # Acesso seguro via model_dump()
        payload_data = data.model_dump()
        keywords_data = payload_data.get('keywords', [])
        
        new_tenant = Tenant(
            owner_id=current_user.id,
            name=data.name,
            social_handle=data.social_handle,
            niche=data.niche,
            keywords=keywords_data,
            falsa_crenca=data.falsa_crenca,
            maior_medo=data.maior_medo,
            transformacao_desejada=data.transformacao_desejada
        )
        db.add(new_tenant)
        db.flush() 
        
    except (OperationalError, ProgrammingError) as db_error:
        db.rollback()
        print(f"⚠️ [AVISO DE SCHEMA] Fallback ativado. Erro: {db_error}")
        try:
            new_tenant = Tenant(
                owner_id=current_user.id,
                name=data.name,
                social_handle=data.social_handle,
                niche=data.niche,
                falsa_crenca=data.falsa_crenca,
                maior_medo=data.maior_medo,
                transformacao_desejada=data.transformacao_desejada
            )
            db.add(new_tenant)
            db.flush()
        except Exception as fallback_error:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Erro crítico irrecuperável: {str(fallback_error)}")
            
    except Exception as fatal_error:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro desconhecido: {str(fatal_error)}")

    # 🛡️ FASE 2: Relacionamentos (Arena, Personas)
    try:
        # Conta do cliente
        db.add(TrackedProfile(tenant_id=new_tenant.id, username=clean_client_handle, niche=data.niche, is_client_account=True))
        
        # 🚀 CORREÇÃO DE VULNERABILIDADE: Verifica se as strings existem e não são vazias antes do split
        payload_data = data.model_dump()
        competitors_str = payload_data.get('competitors', "")
        if competitors_str and isinstance(competitors_str, str) and competitors_str.strip():
            for comp in competitors_str.split(","):
                comp_clean = clean_db_username(comp)
                if comp_clean:
                    db.add(TrackedProfile(tenant_id=new_tenant.id, username=comp_clean, niche=data.niche, is_client_account=False))
                    
        # Personas
        personas_str = payload_data.get('personas', "")
        if personas_str and isinstance(personas_str, str) and personas_str.strip():
            for persona in personas_str.split(","):
                persona_clean = persona.strip()
                if persona_clean:
                    db.add(Persona(tenant_id=new_tenant.id, name=persona_clean))

        db.commit()
        db.refresh(new_tenant)
        
        # =====================================================================
        # 🚀 FASE 3: O GATILHO DE IGNIÇÃO EM BACKGROUND
        # =====================================================================
        tenant_id_for_bg = new_tenant.id
        
        def run_initial_cascade():
            print(f"⏳ [IGNIÇÃO] Iniciando Raspagem Web para o novo cliente ID: {tenant_id_for_bg}")
            try:
                # Importação local para evitar lentidão no boot do servidor
                from modules.workers.worker_osint import OrionOSINT
                osint_worker = OrionOSINT(
                    apify_token=APIFY_TOKEN, 
                    key_sociologo=GEMINI_KEY_SOCIOLOGO,
                    key_espiao=GEMINI_KEY_ESPIAO
                )
                osint_worker.run_full_recon(tenant_id=tenant_id_for_bg)
            except Exception as e_osint:
                print(f"⚠️ Erro ao rodar o Motor OSINT Inicial: {e_osint}")

            try:
                from modules.workers.worker_scout import YouTubeScoutRadar
                w3 = YouTubeScoutRadar(YOUTUBE_API_KEY)
                w3.run_radar_cycle(target_tenant_id=tenant_id_for_bg)
            except Exception as e3:
                print(f"⚠️ Erro ao rodar o Scout Inicial: {e3}")

        # Envia a tarefa para a fila invisível do FastAPI
        background_tasks.add_task(run_initial_cascade)
        
        # Para devolver a resposta exata que o frontend espera (injetando initials)
        tenant_dict = {
            "id": new_tenant.id,
            "name": new_tenant.name,
            "niche": new_tenant.niche,
            "social_handle": new_tenant.social_handle,
            "initials": generate_initials(new_tenant.name)
        }
        return tenant_dict

    except Exception as relation_error:
        db.rollback()
        print(f"❌ [ERRO DE INTEGRIDADE] Falha ao criar ecossistema: {str(relation_error)}")
        raise HTTPException(status_code=400, detail=f"Falha de integridade: {str(relation_error)}")

# =====================================================================
# ROTA 4: FRONTEND INTERNO - Edição de Cliente (Update)
# =====================================================================


@router.put("/tenants/{tenant_id}")
def update_tenant(
    tenant_id: int, 
    data: TenantUpdate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Atualiza as informações vitais de um cliente existente."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado.")
    
    try:
        update_data = data.model_dump(exclude_unset=True)
        
        # Atualização dos campos simples
        if 'name' in update_data:
            tenant.name = update_data['name']
        if 'social_handle' in update_data:
            tenant.social_handle = clean_db_username(update_data['social_handle'])
        if 'niche' in update_data:
            tenant.niche = update_data['niche']
        if 'keywords' in update_data:
            tenant.keywords = update_data['keywords']
        if 'falsa_crenca' in update_data:
            tenant.falsa_crenca = update_data['falsa_crenca']
        if 'maior_medo' in update_data:
            tenant.maior_medo = update_data['maior_medo']
        if 'transformacao_desejada' in update_data:
            tenant.transformacao_desejada = update_data['transformacao_desejada']
        
        # Para atualizações mais complexas como Personas e Competitors,
        # poderíamos recriar as relações, mas para este MVP de edição,
        # vamos atualizar apenas se passados.
        if 'competitors' in update_data and update_data['competitors']:
            # Limpa e recria concorrentes deste tenant
            db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(False)).delete()
            for comp in update_data['competitors'].split(","):
                comp_clean = clean_db_username(comp)
                if comp_clean:
                    db.add(TrackedProfile(tenant_id=tenant.id, username=comp_clean, niche=tenant.niche, is_client_account=False))

        if 'personas' in update_data and update_data['personas']:
            # Limpa e recria personas
            db.query(Persona).filter(Persona.tenant_id == tenant.id).delete()
            for persona in update_data['personas'].split(","):
                persona_clean = persona.strip()
                if persona_clean:
                    db.add(Persona(tenant_id=tenant.id, name=persona_clean))

        db.commit()
        db.refresh(tenant)
        return {"status": "success", "message": "Perfil atualizado com sucesso."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Erro ao atualizar perfil: {str(e)}")

# =====================================================================
# ROTA 5: FRONTEND INTERNO - Expurgar Cliente (Hard Delete)
# =====================================================================
@router.delete("/tenants/{tenant_id}")
def delete_tenant(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Protocolo de Evacuação Singular: Elimina um cliente e todos os seus rastros."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado ou sem permissão de acesso.")
    
    try:
        # Nota de Arquitetura: As vossas tabelas (TrackedProfile, Post, CompetitorAd) 
        # devem possuir Cascade Delete ativado no SQLAlchemy. Caso contrário, 
        # a base de dados vai bloquear a exclusão por Foreign Key constraint.
        db.delete(tenant)
        db.commit()
        print(f"💀 [PURGA] Entidade ID {tenant_id} eliminada com sucesso pelo Admin.")
        return {"status": "success", "message": "Entidade expurgada do Córtex."}
    except IntegrityError as ie:
        db.rollback()
        print(f"❌ [ERRO DE INTEGRIDADE] Falha ao eliminar entidade: {ie}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Falha: Entidade possui dados dependentes (Foreign Key Constraint).")
    except Exception as e:
        db.rollback()
        print(f"❌ [ERRO DE PURGA] Falha ao eliminar entidade: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Falha ao eliminar entidade devido a restrições do Data Lake.")