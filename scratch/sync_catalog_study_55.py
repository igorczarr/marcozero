import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

from apply_study_55 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 134 or matching item
    target_idx = 134
    item_at_134 = catalog[target_idx]
    print(f"Item at 134 before: ID={item_at_134.get('id')}, Title={item_at_134.get('title')}")
    
    if "M5M PRO" not in item_at_134.get('title', '').upper() and item_at_134.get('id') != 3538:
        raise ValueError(f"Unexpected item at index 134: {item_at_134}")
    
    # Update item 134
    catalog[target_idx]['id'] = 3538
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Roberto Altenhofen / Empiricus"
    catalog[target_idx]['original_author'] = "Roberto Altenhofen / Empiricus"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Newsletter Premium"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 58
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3860..3864 if present
    catalog = [it for it in catalog if it.get('id') not in [3860, 3861, 3862, 3863, 3864]]
    
    # Append the 5 new derivative items
    for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": "Derivado",
            "author": "Orion Copywriting Studio / Roberto Altenhofen",
            "original_author": "Orion Copywriting Studio / Roberto Altenhofen",
            "niche": "Finanças / Investimentos / Newsletter Premium",
            "tags": [
                "Empiricus", "Roberto Altenhofen", "M5M PRO", "Mercado em 5 Minutos",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 58,
            "metadata_json": {
                "parent_item_id": 3538,
                "study_id": 58,
                "derivative_type": d_type,
                "source_letter": "Carta 27 — M5M PRO: Retorno Garantido (Roberto Altenhofen / Empiricus)",
                "source_study": "Estudo 55"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 461, f"Expected 461 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 461 items!")

print("\nCatalog synchronization for Study 55 completed successfully!")
