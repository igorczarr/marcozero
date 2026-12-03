try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS
from typing import List, Dict
import time

class ReclameAquiExtractor:
    """
    Extrator de objeções do Reclame Aqui.
    Utiliza uma abordagem de OSINT (Open Source Intelligence) via Google Dorks
    usando o motor do DuckDuckGo para bypassar as pesadas proteções anti-bot
    do Cloudflare do Reclame Aqui.
    """
    def __init__(self):
        self.ddgs = DDGS()

    def extract(self, niche_keyword: str, max_results: int = 20) -> Dict[str, List[Dict]]:
        """
        Busca reclamações amplas sobre um nicho.
        Exemplo: "curso de marketing digital"
        """
        # Dork para forçar a busca apenas em reclamações do Reclame Aqui
        query = f'site:reclameaqui.com.br/reclamacao/ "{niche_keyword}"'
        print(f"[ReclameAqui] Executando Dork de busca: {query}")
        
        results = {"keyword": niche_keyword, "objections": []}
        
        try:
            # Busca no DDG
            search_results = self.ddgs.text(query, region='br-tz', max_results=max_results)
            
            for item in search_results:
                # O título costuma ser a reclamação principal, e o corpo o detalhamento
                title = item.get("title", "").replace(" - Reclame Aqui", "").strip()
                body = item.get("body", "")
                link = item.get("href", "")
                
                # Vamos tentar extrair o nome da empresa pela URL se possível
                # Ex: https://www.reclameaqui.com.br/empresa-x/reclamacao-titulo_ID/
                company = "Desconhecida"
                parts = link.replace("https://www.reclameaqui.com.br/", "").split("/")
                if len(parts) >= 2 and parts[0] != "reclamacao":
                    company = parts[0].replace("-", " ").title()
                    
                results["objections"].append({
                    "company": company,
                    "title": title,
                    "snippet": body,
                    "url": link
                })
                
        except Exception as e:
            print(f"[ReclameAqui] Erro na extração: {e}")
            
        return results

if __name__ == "__main__":
    import json
    extractor = ReclameAquiExtractor()
    # Teste de nicho amplo, sem focar em um concorrente específico
    res = extractor.extract("marketing digital", max_results=5)
    print(json.dumps(res, indent=4, ensure_ascii=False))
