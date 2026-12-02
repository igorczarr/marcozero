import json
import os

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

from apply_study_51 import (
    primary_title, primary_desc, primary_tags, primary_metadata,
    mod1_text, derivatives_data
)

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 126 or matching item
    target_idx = 126
    item_at_126 = catalog[target_idx]
    print(f"Item at 126 before: ID={item_at_126.get('id')}, Title={item_at_126.get('title')}")
    
    if "CHEQUE" not in item_at_126.get('title', '').upper() and item_at_126.get('id') != 3530:
        raise ValueError(f"Unexpected item at index 126: {item_at_126}")
    
    # Update item 126
    catalog[target_idx]['id'] = 3530
    catalog[target_idx]['title'] = primary_title
    catalog[target_idx]['description'] = primary_desc
    catalog[target_idx]['category'] = "Carta de Vendas"
    catalog[target_idx]['author'] = "Felipe Miranda / Empiricus"
    catalog[target_idx]['original_author'] = "Felipe Miranda / Empiricus"
    catalog[target_idx]['item_type'] = "letter"
    catalog[target_idx]['niche'] = "Finanças / Investimentos / Alocação de Ativos"
    catalog[target_idx]['tags'] = primary_tags
    catalog[target_idx]['study_id'] = 54
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = mod1_text
    catalog[target_idx]['metadata_json'] = primary_metadata
    
    # Remove any previous derivatives 3840..3844 if present
    catalog = [it for it in catalog if it.get('id') not in [3840, 3841, 3842, 3843, 3844]]
    
    # Append the 5 new derivative items
    for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": "Derivado",
            "author": "Orion Copywriting Studio / Felipe Miranda",
            "original_author": "Orion Copywriting Studio / Felipe Miranda",
            "niche": "Finanças / Investimentos / Alocação de Ativos",
            "tags": [
                "Empiricus", "Felipe Miranda", "O Cheque", "Carteira Empiricus",
                "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
            ],
            "full_text": d_body,
            "is_active": True,
            "study_id": 54,
            "metadata_json": {
                "parent_item_id": 3530,
                "study_id": 54,
                "derivative_type": d_type,
                "source_letter": "Carta 23 — O Cheque (Felipe Miranda / Carteira Empiricus)",
                "source_study": "Estudo 51"
            }
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 441, f"Expected 441 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 441 items!")

print("\nCatalog synchronization for Study 51 completed successfully!")
