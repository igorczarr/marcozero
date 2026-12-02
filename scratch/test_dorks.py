from duckduckgo_search import DDGS

with DDGS() as ddgs:
    results = list(ddgs.text('site:reclameaqui.com.br "agencia de marketing"', max_results=10))
    for r in results:
        print(r['title'])
