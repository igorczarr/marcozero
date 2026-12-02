with open('modules/central/plan_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

old_seed = '''def seed_catalog(db: Session) -> int:
    """Grava o catalogo no banco em lote unico. So altera (e sobe a versao) quando os campos mudam."""
    changed = 0
    existing = {r.code: r for r in db.query(MissionTemplate).all()}
    for item in list(CATALOG) + list(JOURNEY_MISSIONS):
        fields = _template_fields(item)
        row = existing.get(item["code"])
        if row is None:
            db.add(MissionTemplate(code=item["code"], version=1, **fields))
            changed += 1
            continue
        if any(getattr(row, k) != v for k, v in fields.items()):
            for k, v in fields.items():
                setattr(row, k, v)
            row.version = (row.version or 1) + 1
            changed += 1
    if changed:
        db.commit()
    return changed'''

new_seed = '''def seed_catalog(db: Session) -> int:
    """Grava o catalogo no banco em lote unico. So altera (e sobe a versao) quando os campos mudam."""
    changed = 0
    existing = {r.code: r for r in db.query(MissionTemplate).all()}
    seen = set()
    for item in list(CATALOG) + list(JOURNEY_MISSIONS):
        code = item["code"]
        if code in seen:
            continue
        seen.add(code)
        fields = _template_fields(item)
        row = existing.get(code)
        if row is None:
            new_row = MissionTemplate(code=code, version=1, **fields)
            db.add(new_row)
            existing[code] = new_row
            changed += 1
            continue
        if any(getattr(row, k) != v for k, v in fields.items()):
            for k, v in fields.items():
                setattr(row, k, v)
            row.version = (row.version or 1) + 1
            changed += 1
    if changed:
        db.commit()
    return changed'''

assert old_seed in text, "old_seed not found in plan_engine.py"
text = text.replace(old_seed, new_seed)

with open('modules/central/plan_engine.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated seed_catalog in plan_engine.py successfully!")
