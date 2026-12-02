import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

# Read derivative details from scratch/apply_study_50.py
from apply_study_50 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 130 or matching item
    target_idx = 130
    item_at_130 = catalog[target_idx]
    print(f"Item at 130 before: ID={item_at_130.get('id')}, Title={item_at_130.get('title')}")
    
    # Assert or verify it's the expected item
    if "ESSA TÁTICA SIMPLES" not in item_at_130.get('title', '').upper() and item_at_130.get('id') != 3534:
        raise ValueError(f"Unexpected item at index 130: {item_at_130}")
    
    # Update item 130
    catalog[target_idx]['id'] = 3534
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Sérgio Oba / Empiricus"
    catalog[target_idx]['original_author'] = "Sérgio Oba / Empiricus"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Renda Variável"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 53
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3835..3839 if already appended
    catalog = [it for it in catalog if it.get('id') not in [3835, 3836, 3837, 3838, 3839]]
    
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
                "Empiricus", "Sérgio Oba", "Serious Trader", "Tática Contrarian",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 53,
            "metadata_json": {
                "parent_item_id": 3534,
                "study_id": 53,
                "derivative_type": d_type,
                "source_letter": "Carta 22 — Essa Tática Simples Vai Contra Tudo Que Estão Fazendo no Mercado! (Sérgio Oba)",
                "source_study": "Estudo 50"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 436, f"Expected 436 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 436 items!")

print("\nCatalog synchronization completed successfully!")
