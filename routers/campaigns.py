from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from api.dependencies import get_db, get_current_user
from database.models import Campaign, CampaignGoal, Tenant, User

router = APIRouter(
    prefix="/api/campaigns",
    tags=["Institutional Campaigns & 7-Figure Goals"]
)

class GoalCreate(BaseModel):
    metric_name: str
    target_value: float
    current_value: float = 0.0
    unit: str = "BRL"
    deadline: Optional[datetime] = None

class GoalResponse(BaseModel):
    id: int
    campaign_id: int
    metric_name: str
    target_value: float
    current_value: float
    unit: str
    deadline: Optional[datetime]

    class Config:
        from_attributes = True

class CampaignCreate(BaseModel):
    name: str
    objective: Optional[str] = None
    status: str = "planejamento"
    budget: float = 0.0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    goals: List[GoalCreate] = []

class CampaignResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    objective: Optional[str]
    status: str
    budget: float
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    created_at: datetime
    goals: List[GoalResponse] = []

    class Config:
        from_attributes = True

@router.get("/{tenant_id}", response_model=List[CampaignResponse])
def get_campaigns(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")
        
    return db.query(Campaign).filter(Campaign.tenant_id == tenant_id).all()

@router.post("/{tenant_id}", response_model=CampaignResponse)
def create_campaign(tenant_id: int, payload: CampaignCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    new_campaign = Campaign(
        tenant_id=tenant_id,
        name=payload.name,
        objective=payload.objective,
        status=payload.status,
        budget=payload.budget,
        start_date=payload.start_date,
        end_date=payload.end_date
    )
    db.add(new_campaign)
    db.commit()
    db.refresh(new_campaign)

    for g in payload.goals:
        goal = CampaignGoal(
            campaign_id=new_campaign.id,
            metric_name=g.metric_name,
            target_value=g.target_value,
            current_value=g.current_value,
            unit=g.unit,
            deadline=g.deadline
        )
        db.add(goal)

    db.commit()
    db.refresh(new_campaign)
    return new_campaign
