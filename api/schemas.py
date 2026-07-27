# api/schemas.py
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any

class TenantCreate(BaseModel):
    name: str
    social_handle: str
    niche: str
    personas: str  
    competitors: str  
    keywords: str

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    social_handle: Optional[str] = None
    niche: Optional[str] = None
    personas: Optional[str] = None
    competitors: Optional[str] = None
    keywords: Optional[str] = None

class TenantResponse(BaseModel):
    id: int
    name: str
    initials: str  # 🚀 Adicionado para alimentar o Avatar do Frontend
    social_handle: Optional[str] = ""
    niche: Optional[str] = ""

    model_config = ConfigDict(from_attributes=True)

class BriefingRequest(BaseModel):
    trend_topic: str
    competitor: str

class AdjustmentRequest(BaseModel):
    format_priority: str
    intensity: float

class VortexActionRequest(BaseModel):
    target_id: int
    action: str

class VortexAuthRequest(BaseModel):
    session_cookie: str

class CopyGenerationRequest(BaseModel):
    request_type: str
    brief: str
    parameters: Optional[Dict[str, Any]] = {}

class CopyTrackingRequest(BaseModel):
    external_url: str

class TacticalGenerateRequest(BaseModel):
    source_type: str 
    content: str

class ExternalBriefingSubmit(BaseModel):
    Nome: str
    WhatsApp: str
    Email: str
    Profissao: str
    Instagram: str
    Q01: str = Field(alias="01_Servico_Principal")
    Q02: str = Field(alias="02_Origem_Clientes")
    Q03: str = Field(alias="03_Estrutura_Atual")
    Q04: str = Field(alias="04_Gargalo")
    Q05: str = Field(alias="05_Tempo_Gasto")
    Q06: str = Field(alias="06_Operacao_Atual")
    Q07: str = Field(alias="07_Cenario_Ideal")
    Q08: str = Field(alias="08_Tomada_Decisao")
    Q09: str = Field(alias="09_Faturamento")
    Q10: str = Field(alias="10_Disponibilidade_Investimento")

    model_config = ConfigDict(populate_by_name=True)