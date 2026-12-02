import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from types import SimpleNamespace as NS
from modules.radar.feeds import build_profile
from modules.radar.scout import collect_scout
from modules.radar.studio import build_client_context, select_swipe_references, generate_script

t = NS(name="Clínica Aurora", niche="consultoria financeira", keywords="planejamento financeiro, investimentos",
       falsa_crenca="Investir é coisa de rico", maior_medo="Perder o dinheiro da aposentadoria",
       transformacao_desejada="Segurança financeira sem depender de sorte", competitors=None, strategic_tags=[],
       brand_equity=None, brand_dossier=None)
client = build_client_context(None, t)
r = collect_scout(build_profile(t.niche, t.keywords))
item = next(i for p in r["pillars"] if p["id"] == "narrativa" for i in p["items"])
swipe = select_swipe_references(item, t.niche)
print("ITEM:", item["title"])
print("SWIPE:", [s["titulo"] for s in swipe])
out = generate_script(item, client, swipe)
print(json.dumps(out, ensure_ascii=False, indent=1)[:3500])
