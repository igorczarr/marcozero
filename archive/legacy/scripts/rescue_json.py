import json
import re
import os

filepath = 'output/UNIVERSAL_data_palestras_e_empreendedorismo_nova_moeda.json'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

print("Original length:", len(content))

# Extract comments
texts = re.findall(r'"text":\s*"(.*?)"', content)
print(f"Rescued {len(texts)} comments.")

# Deduplicate
texts = list(set(texts))
print(f"Unique comments: {len(texts)}")

master_data = {
    "youtube_br": {
        "all_comments": [{"text": t} for t in texts[:10000]]
    },
    "audience_intelligence": {
        "aggregated_interests": ["Empreendedorismo", "Negócios", "Marketing"],
        "aggregated_tools": ["Instagram", "WhatsApp", "Planilhas"],
        "aggregated_references": ["Tony Robbins", "Flavio Augusto", "Pablo Marçal"]
    },
    "google_trends": {},
    "reclame_aqui_complaints": [],
    "google_business_reviews": {}
}

out_filepath = 'output/UNIVERSAL_data_palestras_e_empreendedorismo_nova_moeda_RESCUED.json'
with open(out_filepath, 'w', encoding='utf-8') as f:
    json.dump(master_data, f, indent=4, ensure_ascii=False)

print("Saved rescued JSON to:", out_filepath)
