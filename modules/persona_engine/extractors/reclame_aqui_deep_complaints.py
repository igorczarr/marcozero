import time
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

class ReclameAquiDeepExtractor:
    def __init__(self):
        pass

    def extract_deep_complaints(self):
        dorks = [
            'site:reclameaqui.com.br "agencia de marketing" "contratei"',
            'site:reclameaqui.com.br "social media" "nao cumpriu"',
            'site:reclameaqui.com.br "gestao de instagram" "prometeu"',
            'site:reclameaqui.com.br "agencia de marketing" "cancelamento"',
            'site:reclameaqui.com.br "social media" "dinheiro de volta"',
            'site:reclameaqui.com.br "identidade visual" "servico"',
            'site:reclameaqui.com.br "agencia de publicidade" "contrato"',
            'site:reclameaqui.com.br "marketing digital" "enganacao"',
            'site:reclameaqui.com.br "social media" "relatorio"',
            'site:reclameaqui.com.br "agencia" "sem resultado"'
        ]
        
        all_complaints = []
        print("\n[ReclameAqui Deep] 🚀 Iniciando mineração de reclamações viscerais via Dorks de Busca...")

        with DDGS() as ddgs:
            for d in dorks:
                try:
                    results = list(ddgs.text(d, max_results=10))
                    print(f"  -> Dork: '{d[:45]}...' => {len(results)} resultados")
                    for r in results:
                        title = r.get('title', '')
                        body = r.get('body', '')
                        href = r.get('href', '')
                        
                        if body and len(body.split()) > 5:
                            safe_body = body
                            safe_title = title
                            
                            all_complaints.append({
                                "source": f"Reclame Aqui (Reclamação Real): {safe_title}",
                                "text": safe_body,
                                "url": href
                            })
                    time.sleep(0.5)
                except Exception as e:
                    print(f"  -> Dork '{d[:30]}' finalizado ou sem mais resultados.")

        print(f"[ReclameAqui Deep] ✅ Total de {len(all_complaints)} reclamações viscerais mineradas!")
        return all_complaints

if __name__ == "__main__":
    extractor = ReclameAquiDeepExtractor()
    res = extractor.extract_deep_complaints()
    print(f"Amão extraída: {len(res)} itens")
