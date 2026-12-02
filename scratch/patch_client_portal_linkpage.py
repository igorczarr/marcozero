with open('routers/client_portal.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = """    # 2. Busca por tenant.published_page_slug
    tenant = db.query(Tenant).filter(Tenant.published_page_slug == clean_slug).first()
    if tenant and tenant.linkpage_data:
        return {
            "tenant_id": tenant.id,
            "brand_name": tenant.name,
            "linkpage": tenant.linkpage_data
        }"""

repl = """    # 2. Busca por tenant.published_page_slug
    tenant = db.query(Tenant).filter(Tenant.published_page_slug == clean_slug).first()
    if tenant and tenant.linkpage_data:
        # Checagem de direito à Linkpage (somente Anual, Legacy ou Staff; suspenso = 404)
        if tenant.owner_id:
            owner = db.query(User).filter(User.id == tenant.owner_id).first()
            if owner:
                from modules.billing.access import resolve_access
                owner_access = resolve_access(db, owner)
                if not owner_access.has("linkpage") or (owner_access.blocked and owner_access.enforced_block):
                    raise HTTPException(status_code=404, detail="Página não encontrada ou plano não contempla linkpage pública.")
        return {
            "tenant_id": tenant.id,
            "brand_name": tenant.name,
            "linkpage": tenant.linkpage_data
        }"""

assert target in text, "target not found"
text = text.replace(target, repl, 1)

with open('routers/client_portal.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/client_portal.py with linkpage entitlement verification!")
