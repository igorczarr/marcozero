p = "routers/content_studio.py"
with open(p, "r", encoding="utf-8") as f:
    text = f.read()

appendix = '''

class SaveScriptPayload(BaseModel):
    title: str
    format: str = "Reels"
    pillar: Optional[str] = "Autoridade Técnica"
    objective: Optional[str] = "Atrair clientes qualificados"
    hook: str
    body: str
    cta: Optional[str] = ""
    template_name: Optional[str] = "Modelo Autoral"
    reference_id: Optional[str] = None
    status: str = "draft"


@router.post("/save-script")
def save_studio_script(
    payload: SaveScriptPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Salva diretamente uma peça produzida no Estúdio com o gancho/primeira linha registrado para rastreio."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    clean_hook = payload.hook.strip()
    if not clean_hook:
        lines = [line.strip() for line in payload.body.split("\\n") if line.strip()]
        clean_hook = lines[0] if lines else payload.title

    piece = ContentAsset(
        tenant_id=tenant.id,
        title=payload.title,
        channel="instagram",
        format=payload.format.lower(),
        status=payload.status,
        concept=f"{payload.pillar} - {payload.objective}",
        angle="Autoridade fundamentada e clareza de processo",
        hook=clean_hook,
        body=payload.body,
        cta=payload.cta,
        visual_direction="Grid limpo, tipografia editorial e ausência de ruído",
        hypothesis=f"Peça com foco em {payload.pillar} atrairá decisores no {tenant.niche or 'mercado'}.",
        sources_cited=[{
            "template": payload.template_name or "Modelo Autoral",
            "reference_id": payload.reference_id,
            "created_in": "Studio"
        }]
    )
    db.add(piece)
    db.commit()
    db.refresh(piece)

    return {
        "success": True,
        "message": "Peça salva no Estúdio com gancho registrado para rastreio no Instagram!",
        "piece_id": piece.id,
        "hook": piece.hook,
        "tracking_code": f"MZ-{piece.id:04d}"
    }


@router.get("/attribution")
def get_studio_attribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Executa a conferência em tempo real com os posts capturados via Apify.
    Posts não originados no Estúdio são rotulados como 'Não Atribuídos' e não entram nas métricas.
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    from modules.analytics.content_attribution import audit_and_reconcile_studio
    return audit_and_reconcile_studio(db, tenant, current_user)


@router.post("/attribution/reconcile")
def force_attribution_reconcile(
    run_apify_live: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Força reprocessamento da conferência, opcionalmente chamando o Apify ao vivo."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    if run_apify_live and tenant.social_handle:
        try:
            from routers.business_memory import run_live_apify_sync
            clean_handle = tenant.social_handle.replace("@", "").strip()
            run_live_apify_sync(clean_handle, current_user, db, True)
            db.refresh(tenant)
        except Exception as e:
            print(f"[RECONCILE APIFY WARNING] {e}")

    from modules.analytics.content_attribution import audit_and_reconcile_studio
    return audit_and_reconcile_studio(db, tenant, current_user)
'''

if "save_studio_script" not in text:
    text += appendix
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    print("content_studio.py successfully patched!")
else:
    print("Already patched!")
