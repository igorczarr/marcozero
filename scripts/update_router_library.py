import os

def main():
    path = os.path.join(os.getcwd(), 'routers', 'library.py')
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update imports
    old_imp = "from database.marco_zero_models import LibraryItem, LibraryAsset, LibraryUsageRecord, ContentAsset"
    new_imp = "from database.marco_zero_models import LibraryItem, LibraryAsset, LibraryUsageRecord, ContentAsset, LibraryItemStudy\nfrom sqlalchemy.orm import joinedload"
    assert old_imp in content, "old_imp not found"
    content = content.replace(old_imp, new_imp, 1)

    # 2. Add UpsertStudyRequest
    old_req = "class CreateLibraryItemRequest(BaseModel):"
    new_req = """class UpsertStudyRequest(BaseModel):
    study_text: str
    practical_implementation: Optional[str] = None
    title: Optional[str] = None
    actionable_steps: List[str] = []
    key_takeaways: List[str] = []
    framework_breakdown: Dict[str, Any] = {}
    target_niches: List[str] = []
    metadata: Dict[str, Any] = {}


class CreateLibraryItemRequest(BaseModel):"""
    assert old_req in content, "old_req not found"
    content = content.replace(old_req, new_req, 1)

    # 3. Update query in list_library_items to joinedload study
    old_query = "items = query.order_by(LibraryItem.category.asc(), LibraryItem.title.asc()).offset(offset).limit(limit).all()"
    new_query = "items = query.options(joinedload(LibraryItem.study)).order_by(LibraryItem.category.asc(), LibraryItem.title.asc()).offset(offset).limit(limit).all()"
    assert old_query in content, "old_query not found"
    content = content.replace(old_query, new_query, 1)

    # 4. In items_res loop, add commented_study and practical_implementation
    old_append = """        items_res.append({
            "id": it.id,
            "title": it.title,
            "category": it.category,
            "item_type": it.item_type,
            "description": it.description,
            "preview_text": preview,
            "full_text": full_text,"""

    new_append = """        commented_study = (
            it.study.study_text if it.study else (
                it.metadata_json.get("commented_study") if it.metadata_json else None
            )
        )
        practical_impl = (
            it.study.practical_implementation if it.study else (
                it.metadata_json.get("practical_implementation") if it.metadata_json else None
            )
        )

        items_res.append({
            "id": it.id,
            "title": it.title,
            "category": it.category,
            "item_type": it.item_type,
            "description": it.description,
            "preview_text": preview,
            "full_text": full_text,
            "commented_study": commented_study,
            "practical_implementation": practical_impl,"""
    assert old_append in content, "old_append not found"
    content = content.replace(old_append, new_append, 1)

    # 5. In get_library_item_details, also return study info
    old_detail = """    return {
        "id": item.id,
        "title": item.title,
        "category": item.category,
        "item_type": item.item_type,
        "description": item.description,
        "body_text": body,
        "is_locked": is_locked,"""

    new_detail = """    commented_study = (
        item.study.study_text if item.study else (
            item.metadata_json.get("commented_study") if item.metadata_json else None
        )
    )
    practical_impl = (
        item.study.practical_implementation if item.study else (
            item.metadata_json.get("practical_implementation") if item.metadata_json else None
        )
    )

    return {
        "id": item.id,
        "title": item.title,
        "category": item.category,
        "item_type": item.item_type,
        "description": item.description,
        "body_text": body,
        "commented_study": commented_study,
        "practical_implementation": practical_impl,
        "study": {
            "id": item.study.id,
            "title": item.study.title,
            "study_text": item.study.study_text,
            "practical_implementation": item.study.practical_implementation,
            "actionable_steps": item.study.actionable_steps,
            "key_takeaways": item.study.key_takeaways,
            "framework_breakdown": item.study.framework_breakdown,
            "target_niches": item.study.target_niches,
        } if item.study else None,
        "is_locked": is_locked,"""
    assert old_detail in content, "old_detail not found"
    content = content.replace(old_detail, new_detail, 1)

    # 6. Add endpoints to save study
    old_end = "@router.get(\"/categories\")"
    new_end = """@router.post("/items/{item_id}/study")
@router.put("/items/{item_id}/study")
def upsert_library_item_study(
    item_id: int,
    payload: UpsertStudyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    \"\"\"Salva ou atualiza o estudo comentado e implementacao pratica de uma carta/ativo.\"\"\"
    item = db.query(LibraryItem).filter(LibraryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item da biblioteca não encontrado.")

    study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item_id).first()
    if not study:
        study = LibraryItemStudy(
            library_item_id=item_id,
            title=payload.title or f"Estudo: {item.title}",
            study_text=payload.study_text.strip(),
            practical_implementation=payload.practical_implementation.strip() if payload.practical_implementation else None,
            actionable_steps=payload.actionable_steps or [],
            key_takeaways=payload.key_takeaways or [],
            framework_breakdown=payload.framework_breakdown or {},
            target_niches=payload.target_niches or [],
            metadata_json=payload.metadata or {}
        )
        db.add(study)
    else:
        if payload.title:
            study.title = payload.title
        study.study_text = payload.study_text.strip()
        if payload.practical_implementation is not None:
            study.practical_implementation = payload.practical_implementation.strip()
        if payload.actionable_steps:
            study.actionable_steps = payload.actionable_steps
        if payload.key_takeaways:
            study.key_takeaways = payload.key_takeaways
        if payload.framework_breakdown:
            study.framework_breakdown = payload.framework_breakdown
        if payload.target_niches:
            study.target_niches = payload.target_niches
        if payload.metadata:
            study.metadata_json = payload.metadata
        study.updated_at = datetime.now(timezone.utc)

    # Espelho no metadata_json para resiliencia e alta performance
    meta = dict(item.metadata_json or {})
    meta["commented_study"] = payload.study_text.strip()
    if payload.practical_implementation:
        meta["practical_implementation"] = payload.practical_implementation.strip()
    item.metadata_json = meta

    db.commit()
    db.refresh(study)
    return {
        "success": True,
        "study_id": study.id,
        "library_item_id": item.id,
        "message": "Estudo comentado e guia de implementação prática salvos com sucesso!"
    }


@router.get("/categories")"""
    assert old_end in content, "old_end not found"
    content = content.replace(old_end, new_end, 1)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Updated routers/library.py successfully!")

if __name__ == '__main__':
    main()
