from ddgs import DDGS

dorks = [
    'site:reclameaqui.com.br "agencia de marketing" "contratei"',
    'site:reclameaqui.com.br "social media" "nao cumpriu"',
    'site:reclameaqui.com.br "gestao de instagram" "prometeu"',
    'site:reclameaqui.com.br "identidade visual" "atraso"',
    'site:reclameaqui.com.br "agencia de marketing" "cancelamento"',
    'site:reclameaqui.com.br "social media" "dinheiro de volta"'
]

with DDGS() as ddgs:
    for d in dorks:
        print(f"\n=== DORK: {d} ===")
        results = list(ddgs.text(d, max_results=5))
        for r in results:
            title = r.get('title', '')
            body = r.get('body', '')
            safe_title = title.encode('ascii', 'ignore').decode('ascii')
            safe_body = body.encode('ascii', 'ignore').decode('ascii')
            print(f"Title: {safe_title}")
            print(f"Body: {safe_body}")
            print("-" * 40)
