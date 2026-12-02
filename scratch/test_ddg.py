from duckduckgo_search import DDGS
import json

res = DDGS().text('"reclame aqui" "marketing digital"', region='br-tz', max_results=10)
print(json.dumps(list(res), indent=2))
