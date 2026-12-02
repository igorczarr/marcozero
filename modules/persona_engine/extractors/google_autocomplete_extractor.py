import requests
import json
import urllib.parse
from typing import List, Dict, Any

class GoogleAutocompleteExtractor:
    """
    Extrator de intenções de busca via Google Suggest API.
    Simula o funcionamento do AnswerThePublic/AlsoAsked coletando a árvore de dúvidas
    com base em prefixos e sufixos de intenção associados a uma palavra-chave.
    """
    
    def __init__(self):
        self.endpoint = "http://suggestqueries.google.com/complete/search"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # Estrutura base de pesquisa (AnswerThePublic style)
        self.intent_modifiers = {
            "questions": ["como", "o que é", "por que", "onde", "quando", "qual", "quem"],
            "prepositions": ["para", "com", "sem", "a", "de", "em"],
            "comparisons": ["vs", "versus", "ou", "e"]
        }

    def _fetch_suggestions(self, query: str) -> List[str]:
        """Faz a chamada à API do Google e retorna a lista de sugestões."""
        params = {
            "client": "chrome",
            "q": query,
            "hl": "pt-BR",
            "gl": "br"
        }
        try:
            response = requests.get(self.endpoint, params=params, headers=self.headers, timeout=10)
            if response.status_code == 200:
                # O formato do retorno é ["query", ["sugestao1", "sugestao2", ...]]
                data = response.json()
                if len(data) > 1 and isinstance(data[1], list):
                    return data[1]
        except Exception as e:
            print(f"[Google Autocomplete] Erro ao buscar '{query}': {e}")
        return []

    def extract(self, keyword: str) -> Dict[str, List[str]]:
        """
        Extrai as intenções completas baseadas na palavra-chave.
        Retorna um dicionário categorizado.
        """
        results = {
            "direct": [],
            "questions": [],
            "prepositions": [],
            "comparisons": []
        }
        
        # 1. Sugestões diretas
        print(f"[Google Autocomplete] Buscando intenções diretas para '{keyword}'...")
        results["direct"] = self._fetch_suggestions(keyword)
        
        # 2. Perguntas (Prefixos)
        for question in self.intent_modifiers["questions"]:
            query = f"{question} {keyword}"
            print(f"[Google Autocomplete] Buscando: {query}...")
            suggestions = self._fetch_suggestions(query)
            results["questions"].extend(suggestions)
            
        # 3. Preposições (Sufixos)
        for prep in self.intent_modifiers["prepositions"]:
            query = f"{keyword} {prep}"
            print(f"[Google Autocomplete] Buscando: {query}...")
            suggestions = self._fetch_suggestions(query)
            results["prepositions"].extend(suggestions)
            
        # 4. Comparações (Sufixos)
        for comp in self.intent_modifiers["comparisons"]:
            query = f"{keyword} {comp}"
            print(f"[Google Autocomplete] Buscando: {query}...")
            suggestions = self._fetch_suggestions(query)
            results["comparisons"].extend(suggestions)
            
        # Limpar duplicatas mantendo a ordem
        for key in results:
            seen = set()
            clean_list = []
            for item in results[key]:
                if item not in seen:
                    seen.add(item)
                    clean_list.append(item)
            results[key] = clean_list
            
        return results

class GoogleTrendsExtractor:
    """
    Extrator de tendências via Google Trends (requer pytrends).
    """
    def extract(self, keyword: str) -> Dict[str, Any]:
        print(f"[Google Trends] Buscando tendências para '{keyword}'...")
        try:
            from pytrends.request import TrendReq
            pytrends = TrendReq(hl='pt-BR', tz=180)
            pytrends.build_payload([keyword], cat=0, timeframe='today 12-m', geo='BR', gprop='')
            
            # Related Queries
            related_queries = pytrends.related_queries()
            queries_data = related_queries.get(keyword, {})
            
            top = queries_data.get('top')
            rising = queries_data.get('rising')
            
            return {
                "top_queries": top.to_dict('records') if top is not None else [],
                "rising_queries": rising.to_dict('records') if rising is not None else []
            }
        except ImportError:
            print("[Google Trends] Biblioteca 'pytrends' não instalada. Retornando dados vazios.")
            return {"top_queries": [], "rising_queries": []}
        except Exception as e:
            print(f"[Google Trends] Erro na extração: {e}")
            return {"top_queries": [], "rising_queries": []}

if __name__ == "__main__":
    extractor = GoogleAutocompleteExtractor()
    res = extractor.extract("marketing digital")
    print(json.dumps(res, indent=4, ensure_ascii=False))
    
    trends = GoogleTrendsExtractor()
    res_trends = trends.extract("marketing digital")
    print(json.dumps(res_trends, indent=4, ensure_ascii=False))

