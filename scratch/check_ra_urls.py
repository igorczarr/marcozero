import json

with open('output/MASSIVE_dossie_bruto_design_socialmedia_b2b.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

ra = data.get('reclame_aqui_complaints', [])
complaint_urls = []
for item in ra:
    url = item.get("url", "")
    print(f"Title: {item.get('source')}")
    print(f"URL: {url}")
    if "/empresa/" in url and not url.endswith("/empresa/") and not url.endswith("/lista-reclamacoes/"):
        complaint_urls.append(url)
    print("-" * 50)

print(f"\nTotal RA items: {len(ra)}")
print(f"Direct complaint URLs found: {len(complaint_urls)}")
for u in complaint_urls:
    print(f" - {u}")
