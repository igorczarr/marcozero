with open('routers/library.py', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Imports
target_import = "from database.models import User, Tenant"
repl_import = """from database.models import User, Tenant
from modules.billing.access import resolve_access, require_feature"""
assert target_import in text, "target_import not found"
text = text.replace(target_import, repl_import, 1)

# 2. list_library_items
target_list = """    total = query.count()
    items = query.order_by(LibraryItem.category.asc(), LibraryItem.title.asc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": it.id,
                "title": it.title,
                "category": it.category,
                "item_type": it.item_type,
                "description": it.description,
                "preview_text": it.body_text[:280] + ("..." if len(it.body_text) > 280 else ""),
                "full_text": it.body_text,
                "tags": it.tags,
                "original_author": it.original_author,
                "rights_status": it.rights_status,
                "source_url": it.source_url,
                "metadata": it.metadata_json or {},
                "created_at": it.created_at.isoformat() if it.created_at else None
            }
            for it in items
        ]
    }"""

repl_list = """    total = query.count()
    items = query.order_by(LibraryItem.category.asc(), LibraryItem.title.asc()).offset(offset).limit(limit).all()

    access = resolve_access(db, current_user)
    has_full_library = access.has("library_full")

    items_res = []
    for it in items:
        is_global = (it.tenant_id is None)
        is_locked = is_global and not has_full_library

        if is_locked:
            preview = it.body_text[:140] + ("..." if len(it.body_text) > 140 else "") + " [Conteúdo restrito no teste gratuito]"
            full_text = "[CONTEÚDO BLOQUEADO NO TESTE GRATUITO]\\n\\nEste ativo da Biblioteca Estratégica é exclusivo para assinantes ativos do Marco Zero. Assine o plano para ler, clonar e implementar esta carta no seu negócio."
        else:
            preview = it.body_text[:280] + ("..." if len(it.body_text) > 280 else "")
            full_text = it.body_text

        items_res.append({
            "id": it.id,
            "title": it.title,
            "category": it.category,
            "item_type": it.item_type,
            "description": it.description,
            "preview_text": preview,
            "full_text": full_text,
            "is_locked": is_locked,
            "tags": it.tags,
            "original_author": it.original_author,
            "rights_status": it.rights_status,
            "source_url": it.source_url,
            "metadata": it.metadata_json or {},
            "created_at": it.created_at.isoformat() if it.created_at else None
        })

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_full_access": has_full_library,
        "items": items_res
    }"""
assert target_list in text, "target_list not found"
text = text.replace(target_list, repl_list, 1)

# 3. get_library_item_details
target_details = """    assets = db.query(LibraryAsset).filter(LibraryAsset.library_item_id == item.id).all()

    return {
        "id": item.id,
        "title": item.title,
        "category": item.category,
        "item_type": item.item_type,
        "description": item.description,
        "body_text": item.body_text,
        "tags": item.tags,"""

repl_details = """    access = resolve_access(db, current_user)
    has_full_library = access.has("library_full")
    is_global = (item.tenant_id is None)
    is_locked = is_global and not has_full_library

    if is_locked:
        body = "[CONTEÚDO BLOQUEADO NO TESTE GRATUITO]\\n\\nEste ativo da Biblioteca Estratégica é exclusivo para assinantes ativos do Marco Zero. Assine o plano para ler, clonar e implementar esta carta no seu negócio."
        assets = []
    else:
        body = item.body_text
        assets = db.query(LibraryAsset).filter(LibraryAsset.library_item_id == item.id).all()

    return {
        "id": item.id,
        "title": item.title,
        "category": item.category,
        "item_type": item.item_type,
        "description": item.description,
        "body_text": body,
        "is_locked": is_locked,
        "tags": item.tags,"""
assert target_details in text, "target_details not found"
text = text.replace(target_details, repl_details, 1)

# 4. clone_library_item
target_clone = """@router.post("/items/{item_id}/clone")
def clone_library_item(
    item_id: int,
    payload: CloneItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):"""

repl_clone = """@router.post("/items/{item_id}/clone")
def clone_library_item(
    item_id: int,
    payload: CloneItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _access = Depends(require_feature("library_full"))
):"""
assert target_clone in text, "target_clone not found"
text = text.replace(target_clone, repl_clone, 1)

with open('routers/library.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/library.py with trial restriction & lock logic!")
