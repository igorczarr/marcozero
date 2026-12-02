import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

from apply_study_54 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 131 or matching item
    target_idx = 131
    item_at_131 = catalog[target_idx]
    print(f"Item at 131 before: ID={item_at_131.get('id')}, Title={item_at_131.get('title')}")
    
    if "ESTRATÉGIA PARA GANHAR NO CURTO PRAZO" not in item_at_131.get('title', '').upper() and item_at_131.get('id') != 3535:
        raise ValueError(f"Unexpected item at index 131: {item_at_131}")
    
    # Update item 131
    catalog[target_idx]['id'] = 3535
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Max Bohm / Empiricus"
    catalog[target_idx]['original_author'] = "Max Bohm / Empiricus"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Long & Short"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 57
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3855..3859 if present
    catalog = [it for it in catalog if it.get('id') not in [3855, 3856, 3857, 3858, 3859]]
    
    # Append the 5 new derivative items
    for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": "Derivado",
            "author": "Orion Copywriting Studio / Max Bohm",
            "original_author": "Orion Copywriting Studio / Max Bohm",
            "niche": "Finanças / Investimentos / Long & Short",
            "tags": [
                "Empiricus", "Max Bohm", "Long & Short", "Performance Relativa",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 57,
            "metadata_json": {
                "parent_item_id": 3535,
                "study_id": 57,
                "derivative_type": d_type,
                "source_letter": "Carta 26 — Estratégia Para Ganhar no Curto Prazo (Empiricus Long & Short / Max Bohm)",
                "source_study": "Estudo 54"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 456, f"Expected 456 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 456 items!")

print("\nCatalog synchronization for Study 54 completed successfully!")
