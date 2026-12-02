path = 'routers/client_portal.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '''        "unlocked_volumes": {
            "vol1_persona": True,                    # Imediato
            "vol2_branding": days_active >= 7,       # Dia 7
            "vol3_mercado": days_active >= 14,       # Dia 14
            "vol4_copywriting": days_active >= 21,   # Dia 21
            "vol5_conteudo": days_active >= 28       # Dia 28
        }
    }'''

replacement = '''        "unlocked_volumes": {
            "vol1_persona": True,                    # Imediato
            "vol2_branding": days_active >= 7,       # Dia 7
            "vol3_mercado": days_active >= 14,       # Dia 14
            "vol4_copywriting": days_active >= 21,   # Dia 21
            "vol5_conteudo": days_active >= 28       # Dia 28
        },
        "volumes": _serialize_study_volumes(db, tenant)
    }'''

helper_fn = '''def _serialize_study_volumes(db: Session, tenant: Tenant) -> Dict[str, Any]:
    from modules.central.map_engine import get_or_create_strategic_map
    smap = get_or_create_strategic_map(db, tenant)
    pillars = (smap.pillars_data or {}) if smap else {}
    
    p_persona = pillars.get("persona", {})
    p_branding = pillars.get("branding", {})
    p_mercado = pillars.get("mercado", {})
    p_copy = pillars.get("copywriting", {})
    p_editorial = pillars.get("editorial", {})

    return {
        "v1": {
            "title": p_persona.get("title", "Persona & Psicografia de Compra"),
            "summary": p_persona.get("summary", ""),
            "content": p_persona.get("summary", "") + ("\\n\\nDiretrizes Executivas:\\n• " + "\\n• ".join(p_persona.get("executive_points", [])) if p_persona.get("executive_points") else ""),
            "executive_points": p_persona.get("executive_points", []),
            "details": p_persona.get("details", {})
        },
        "v2": {
            "title": p_branding.get("title", "Branding & Território de Autoridade"),
            "summary": p_branding.get("summary", ""),
            "content": p_branding.get("summary", "") + ("\\n\\nDiretrizes Executivas:\\n• " + "\\n• ".join(p_branding.get("executive_points", [])) if p_branding.get("executive_points") else ""),
            "executive_points": p_branding.get("executive_points", []),
            "details": p_branding.get("details", {})
        },
        "v3": {
            "title": p_mercado.get("title", "Inteligência Competitiva & Mercado"),
            "summary": p_mercado.get("summary", ""),
            "content": p_mercado.get("summary", "") + ("\\n\\nDiretrizes Executivas:\\n• " + "\\n• ".join(p_mercado.get("executive_points", [])) if p_mercado.get("executive_points") else ""),
            "executive_points": p_mercado.get("executive_points", []),
            "details": p_mercado.get("details", {})
        },
        "v4": {
            "title": p_copy.get("title", "Copywriting & Mecanismo Único"),
            "summary": p_copy.get("summary", ""),
            "content": p_copy.get("summary", "") + ("\\n\\nDiretrizes Executivas:\\n• " + "\\n• ".join(p_copy.get("executive_points", [])) if p_copy.get("executive_points") else ""),
            "executive_points": p_copy.get("executive_points", []),
            "details": p_copy.get("details", {})
        },
        "v5": {
            "title": p_editorial.get("title", "Linha Editorial & Aquisição de Demanda"),
            "summary": p_editorial.get("summary", ""),
            "content": p_editorial.get("summary", "") + ("\\n\\nDiretrizes Executivas:\\n• " + "\\n• ".join(p_editorial.get("executive_points", [])) if p_editorial.get("executive_points") else ""),
            "executive_points": p_editorial.get("executive_points", []),
            "details": p_editorial.get("details", {})
        }
    }

'''

normalized_content = content.replace('\r\n', '\n')
normalized_target = target.replace('\r\n', '\n')
normalized_replacement = replacement.replace('\r\n', '\n')

if normalized_target in normalized_content:
    new_content = normalized_content.replace(normalized_target, normalized_replacement)
    # Add helper_fn right before get_portal_status
    if "def get_portal_status(" in new_content:
        new_content = new_content.replace("def get_portal_status(", helper_fn + "def get_portal_status(")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully updated client_portal.py")
else:
    print("Could not find target in client_portal.py")
