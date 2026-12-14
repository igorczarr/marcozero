# routers/branding.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

# Importações Fundacionais
from api.dependencies import get_db, get_current_user
from database.models import User, Tenant, BrandIdentity
from modules.billing.access import require_active_access

# =========================================================================
# SCHEMAS PYDANTIC (Espelho exato da interface BrandDNA do TypeScript)
# =========================================================================
class CategoryPOV(BaseModel):
    categoryName: str
    oldWay: str
    newWay: str
    inevitableShift: str

class Semiotics(BaseModel):
    blacklist: List[str]
    sensoryAnchors: List[str]

class BeliefSystem(BaseModel):
    creationMyth: str
    rituals: List[str]
    pagans: List[str]

class Polarization(BaseModel):
    targetEnemy: str
    crisisMatrix: str

class BrandDNAPayload(BaseModel):
    categoryPOV: CategoryPOV
    semiotics: Semiotics
    beliefSystem: BeliefSystem
    polarization: Polarization

# =========================================================================
# ROTAS DO CÓRTEX SEMIÓTICO
# =========================================================================
router = APIRouter(
    prefix="/api/branding",
    tags=["Brand Equity & Semiotics"],
    dependencies=[Depends(require_active_access)],
)

@router.get("/{tenant_id}")
def get_brand_dna(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Busca o DNA da Marca. Retorna 404 se o Lead ainda não tiver um configurado (Empty State)."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Firewall: Acesso negado a esta entidade.")

    brand_identity = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
    
    if not brand_identity or not brand_identity.dna_payload:
        raise HTTPException(status_code=404, detail="DNA da Marca não inicializado.")

    return brand_identity.dna_payload

@router.post("/{tenant_id}")
def save_brand_dna(tenant_id: int, payload: BrandDNAPayload, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Forja ou atualiza o DNA da Marca no banco de dados."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Firewall: Acesso negado a esta entidade.")

    brand_identity = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
    
    # Atualiza se existir, Cria se for novo
    if brand_identity:
        brand_identity.dna_payload = payload.model_dump()
    else:
        brand_identity = BrandIdentity(
            tenant_id=tenant.id,
            dna_payload=payload.model_dump()
        )
        db.add(brand_identity)
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao salvar DNA: {e}")
    return {"status": "success", "message": "DNA da Marca sincronizado com os satélites de IA."}