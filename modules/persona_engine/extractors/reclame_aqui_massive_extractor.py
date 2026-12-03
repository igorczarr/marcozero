import time
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

class ReclameAquiMassiveExtractor:
    def __init__(self):
        pass

    def extract(self, search_query: str, max_complaints: int = 50):
        print(f"\n[ReclameAqui Massive] Iniciando extração de dores e calotes para: '{search_query}'")
        extracted_data = {"objections": []}
        
        # Busca reclamações no domínio reclameaqui.com.br sem exigir frase exata multi-palavra rígida
        dork_query = f"site:reclameaqui.com.br {search_query}"

        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(dork_query, max_results=max_complaints))

                print(f" -> {len(results)} páginas do ReclameAqui encontradas via Dorking")

                count = 0
                for r in results:
                    title = (r.get("title") or "").strip()
                    body = (r.get("body") or "").strip()
                    href = (r.get("href") or "").strip()

                    is_ra = ("reclameaqui.com.br" in href.lower()) or ("reclame" in title.lower())
                    if is_ra and body:
                        extracted_data["objections"].append({
                            "source": title if "reclame" in title.lower() else f"Reclame Aqui: {title}",
                            "text": body,
                            "url": href or "https://www.reclameaqui.com.br",
                        })
                        count += 1
                        
                print(f"[ReclameAqui Massive] Concluído! {count} reclamações brutas extraídas.")
                return extracted_data
                
        except Exception as e:
            print(f"[ReclameAqui Massive] Erro crítico na busca: {e}")
            return extracted_data
