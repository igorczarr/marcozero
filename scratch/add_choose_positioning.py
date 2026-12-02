path = 'routers/business_memory.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '''class BusinessProfileSchema(BaseModel):'''

new_class = '''class ChoosePositioningPayload(BaseModel):
    positioning_name: str
    thesis: str
    unique_mechanism: Optional[str] = None


class BusinessProfileSchema(BaseModel):'''

endpoint = '''@router.post("/choose-positioning")
def choose_positioning(
    payload: ChoosePositioningPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Permite ao cliente escolher ativamente sua tese de posicionamento entre as opções do Dossiê."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)

    raw = dict(briefing.raw_data or {})
    raw["active_positioning"] = payload.positioning_name
    raw["active_thesis"] = payload.thesis
    if payload.unique_mechanism:
        raw["differentiation"] = payload.unique_mechanism
    briefing.raw_data = raw

    tenant.transformacao_desejada = payload.thesis
    db.commit()

    from modules.central.map_engine import get_or_create_strategic_map
    get_or_create_strategic_map(db, tenant, force_refresh=True)

    return {
        "status": "success",
        "message": f"Tese '{payload.positioning_name}' adotada com sucesso!",
        "active_positioning": payload.positioning_name,
        "thesis": payload.thesis,
    }


'''

normalized_content = content.replace('\r\n', '\n')
if target in normalized_content:
    normalized_content = normalized_content.replace(target, new_class)
    # Add endpoint right before @router.post("/linkpage-briefing")
    lp_target = '@router.post("/linkpage-briefing")'
    if lp_target in normalized_content:
        normalized_content = normalized_content.replace(lp_target, endpoint + lp_target)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(normalized_content)
        print("Successfully added choose-positioning endpoint to business_memory.py")
    else:
        print("Could not find lp_target in business_memory.py")
else:
    print("Could not find target in business_memory.py")
