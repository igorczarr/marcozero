import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

from apply_study_53 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 135 or matching item
    target_idx = 135
    item_at_135 = catalog[target_idx]
    print(f"Item at 135 before: ID={item_at_135.get('id')}, Title={item_at_135.get('title')}")
    
    if "MICROCAP ALERT" not in item_at_135.get('title', '').upper() and item_at_135.get('id') != 3539:
        raise ValueError(f"Unexpected item at index 135: {item_at_135}")
    
    # Update item 135
    catalog[target_idx]['id'] = 3539
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Empiricus Research"
    catalog[target_idx]['original_author'] = "Empiricus Research"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Microcaps"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 56
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3850..3854 if present
    catalog = [it for it in catalog if it.get('id') not in [3850, 3851, 3852, 3853, 3854]]
    
    # Append the 5 new derivative items
    for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": "Derivado",
            "author": "Orion Copywriting Studio / Empiricus",
            "original_author": "Orion Copywriting Studio / Empiricus",
            "niche": "Finanças / Investimentos / Microcaps",
            "tags": [
                "Empiricus", "Microcap Alert", "Microcaps", "Ações Fora do Radar",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 56,
            "metadata_json": {
                "parent_item_id": 3539,
                "study_id": 56,
                "derivative_type": d_type,
                "source_letter": "Carta 25 — O Código Secreto Para a Multiplicação de Capital (Microcap Alert)",
                "source_study": "Estudo 53"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 451, f"Expected 451 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 451 items!")

print("\nCatalog synchronization for Study 53 completed successfully!")
