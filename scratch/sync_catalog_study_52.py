import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

from apply_study_52 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 129 or matching item
    target_idx = 129
    item_at_129 = catalog[target_idx]
    print(f"Item at 129 before: ID={item_at_129.get('id')}, Title={item_at_129.get('title')}")
    
    if "CONTRARIAN" not in item_at_129.get('title', '').upper() and item_at_129.get('id') != 3533:
        raise ValueError(f"Unexpected item at index 129: {item_at_129}")
    
    # Update item 129
    catalog[target_idx]['id'] = 3533
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Sérgio Oba / Empiricus"
    catalog[target_idx]['original_author'] = "Sérgio Oba / Empiricus"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Renda Variável"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 55
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3845..3849 if present
    catalog = [it for it in catalog if it.get('id') not in [3845, 3846, 3847, 3848, 3849]]
    
    # Append the 5 new derivative items
    for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": "Derivado",
            "author": "Orion Copywriting Studio / Sérgio Oba",
            "original_author": "Orion Copywriting Studio / Sérgio Oba",
            "niche": "Finanças / Investimentos / Renda Variável",
            "tags": [
                "Empiricus", "Sérgio Oba", "Serious Trader", "Contrarian Trader",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 55,
            "metadata_json": {
                "parent_item_id": 3533,
                "study_id": 55,
                "derivative_type": d_type,
                "source_letter": "Carta 24 — Contrarian Trader: A rentabilidade de 5 anos na Bolsa em apenas uma operação (Sérgio Oba)",
                "source_study": "Estudo 52"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 446, f"Expected 446 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 446 items!")

print("\nCatalog synchronization for Study 52 completed successfully!")
