from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import asc
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from api.dependencies import get_db
from database.models import TesseraColumn, TesseraTask, Tenant, User
from routers.auth import get_current_user

router = APIRouter(
    prefix="/api/tessera",
    tags=["Tessera Kanban"]
)

# =====================================================================
# SCHEMAS (Pydantic)
# =====================================================================
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: str = "normal"
    order_index: int = 0

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    order_index: Optional[int] = None
    column_id: Optional[int] = None

class TaskResponse(BaseModel):
    id: int
    column_id: int
    title: str
    description: Optional[str]
    assigned_to: Optional[str]
    due_date: Optional[datetime]
    priority: str
    order_index: int
    created_at: datetime

    class Config:
        orm_mode = True

class ColumnCreate(BaseModel):
    name: str
    order_index: int = 0

class ColumnUpdate(BaseModel):
    name: Optional[str] = None
    order_index: Optional[int] = None

class ColumnResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    order_index: int
    tasks: List[TaskResponse] = []

    class Config:
        orm_mode = True

# =====================================================================
# ROTAS DE COLUNAS
# =====================================================================

@router.get("/{tenant_id}/columns", response_model=List[ColumnResponse])
def get_columns(tenant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Verify tenant access
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")
    
    columns = db.query(TesseraColumn).filter(TesseraColumn.tenant_id == tenant_id).order_by(asc(TesseraColumn.order_index)).all()
    
    # Pre-sort tasks for each column
    for col in columns:
        col.tasks.sort(key=lambda t: t.order_index)
        
    return columns

@router.post("/{tenant_id}/columns", response_model=ColumnResponse)
def create_column(tenant_id: int, payload: ColumnCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")
    
    new_col = TesseraColumn(
        tenant_id=tenant_id,
        name=payload.name,
        order_index=payload.order_index
    )
    db.add(new_col)
    db.commit()
    db.refresh(new_col)
    return new_col

@router.patch("/columns/{column_id}", response_model=ColumnResponse)
def update_column(column_id: int, payload: ColumnUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    col = db.query(TesseraColumn).filter(TesseraColumn.id == column_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="Coluna não encontrada.")
    
    tenant = db.query(Tenant).filter(Tenant.id == col.tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Acesso negado.")
    
    if payload.name is not None:
        col.name = payload.name
    if payload.order_index is not None:
        col.order_index = payload.order_index
        
    db.commit()
    db.refresh(col)
    
    col.tasks.sort(key=lambda t: t.order_index)
    return col

@router.delete("/columns/{column_id}")
def delete_column(column_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    col = db.query(TesseraColumn).filter(TesseraColumn.id == column_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="Coluna não encontrada.")
    
    tenant = db.query(Tenant).filter(Tenant.id == col.tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Acesso negado.")
    
    db.delete(col)
    db.commit()
    return {"message": "Coluna deletada com sucesso"}

# =====================================================================
# ROTAS DE TAREFAS
# =====================================================================

@router.post("/columns/{column_id}/tasks", response_model=TaskResponse)
def create_task(column_id: int, payload: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    col = db.query(TesseraColumn).filter(TesseraColumn.id == column_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="Coluna não encontrada.")
    
    tenant = db.query(Tenant).filter(Tenant.id == col.tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Acesso negado.")
        
    new_task = TesseraTask(
        column_id=column_id,
        title=payload.title,
        description=payload.description,
        assigned_to=payload.assigned_to,
        due_date=payload.due_date,
        priority=payload.priority,
        order_index=payload.order_index
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(TesseraTask).filter(TesseraTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
    
    col = db.query(TesseraColumn).filter(TesseraColumn.id == task.column_id).first()
    tenant = db.query(Tenant).filter(Tenant.id == col.tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Acesso negado.")
    
    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.assigned_to is not None:
        task.assigned_to = payload.assigned_to
    if payload.due_date is not None:
        task.due_date = payload.due_date
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.order_index is not None:
        task.order_index = payload.order_index
    if payload.column_id is not None:
        # Move to another column
        new_col = db.query(TesseraColumn).filter(TesseraColumn.id == payload.column_id, TesseraColumn.tenant_id == col.tenant_id).first()
        if not new_col:
            raise HTTPException(status_code=400, detail="Coluna destino inválida.")
        task.column_id = payload.column_id
        
    db.commit()
    db.refresh(task)
    return task

@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(TesseraTask).filter(TesseraTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
        
    col = db.query(TesseraColumn).filter(TesseraColumn.id == task.column_id).first()
    tenant = db.query(Tenant).filter(Tenant.id == col.tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=403, detail="Acesso negado.")
        
    db.delete(task)
    db.commit()
    return {"message": "Tarefa deletada com sucesso"}
