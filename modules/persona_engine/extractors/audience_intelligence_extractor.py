import sys
import time
import json
import requests
from typing import List, Dict, Any

# Ensure proper encoding for stdout
sys.stdout.reconfigure(encoding='utf-8')

class AudienceIntelligenceExtractor:
    def __init__(self):
        # Modifiers organized by category
        self.categories_pt = {
            "duvidas": ["como", "o que é", "por que", "quando", "onde", "qual", "quem", "quanto custa"],
            "rotina": ["rotina de", "dia a dia de", "como é ser", "como funciona"],
            "ferramentas": ["ferramenta para", "app para", "plataforma para", "software para", "site para"],
            "aprendizado": ["curso de", "livro sobre", "dicas de", "passo a passo", "tutorial de", "exemplo de", "template de"],
            "comparacoes": ["vs", "ou", "melhor", "diferença entre", "alternativa a", "vale a pena"],
            "intencao_compra": ["comprar", "contratar", "preço de", "quanto custa", "plano de", "grátis"],
            "problemas": ["erro de", "problema com", "não consigo", "dificuldade com"],
            "referencias": ["melhor", "top", "referência em", "quem é o melhor", "principal"]
        }
        
        self.categories_en = {
            "duvidas": ["how", "what is", "why", "when", "where", "which", "who", "how much"],
            "rotina": ["routine of", "day in the life of", "what is it like to be", "how does it work"],
            "ferramentas": ["tool for", "app for", "platform for", "software for", "site for"],
            "aprendizado": ["course on", "book about", "tips for", "step by step", "tutorial for", "example of", "template for"],
            "comparacoes": ["vs", "or", "best", "difference between", "alternative to", "is it worth"],
            "intencao_compra": ["buy", "hire", "price of", "how much is", "plan for", "free"],
            "problemas": ["error", "problem with", "i can't", "difficulty with"],
            "referencias": ["best", "top", "reference in", "who is the best", "main"]
        }
        
        self.categories_es = {
            "duvidas": ["cómo", "qué es", "por qué", "cuándo", "dónde", "cuál", "quién", "cuánto cuesta"],
            "rotina": ["rutina de", "día a día de", "cómo es ser", "cómo funciona"],
            "ferramentas": ["herramienta para", "app para", "plataforma para", "software para", "sitio para"],
            "aprendizado": ["curso de", "libro sobre", "consejos para", "paso a paso", "tutorial de", "ejemplo de", "plantilla de"],
            "comparacoes": ["vs", "o", "mejor", "diferencia entre", "alternativa a", "vale la pena"],
            "intencao_compra": ["comprar", "contratar", "precio de", "cuánto cuesta", "plan de", "gratis"],
            "problemas": ["error de", "problema con", "no puedo", "dificultad con"],
            "referencias": ["mejor", "top", "referencia en", "quién es el mejor", "principal"]
        }

        self.langs = {
            "pt": self.categories_pt,
            "en": self.categories_en,
            "es": self.categories_es
        }

    def _google_suggest(self, query: str, lang: str) -> List[str]:
        url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={query}&hl={lang}"
        try:
            time.sleep(0.3)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if len(data) > 1 and isinstance(data[1], list):
                return data[1]
        except Exception as e:
            print(f"[Audience Intelligence] ❌ Error fetching Google Suggest for '{query}' in {lang}: {e}")
        return []

    def _youtube_suggest(self, query: str, lang: str) -> List[str]:
        url = f"https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&q={query}&hl={lang}"
        try:
            time.sleep(0.3)
            # The YouTube endpoint might return JSONP format if client=youtube is used without modifications.
            # Using firefox client with ds=yt usually works cleanly for JSON.
            # Let's use client=firefox&ds=yt for clean JSON response
            url_clean = f"https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q={query}&hl={lang}"
            response = requests.get(url_clean, timeout=10)
            response.raise_for_status()
            data = response.json()
            if len(data) > 1 and isinstance(data[1], list):
                return data[1]
        except Exception as e:
            print(f"[Audience Intelligence] ❌ Error fetching YouTube Suggest for '{query}' in {lang}: {e}")
        return []

    def extract(self, keyword: str) -> Dict[str, Any]:
        print(f"[Audience Intelligence] 🔍 Extracting intelligence for keyword: '{keyword}'")
        
        result = {
            "keyword": keyword,
            "google_autocomplete": { "pt": {}, "en": {}, "es": {} },
            "youtube_suggest": { "pt": [], "en": [], "es": [] }
        }

        for lang, categories in self.langs.items():
            print(f"[Audience Intelligence] ⏳ Processing language: {lang.upper()}")
            
            # YouTube Suggest (base keyword)
            yt_results = self._youtube_suggest(keyword, lang)
            result["youtube_suggest"][lang] = yt_results
            
            # Google Autocomplete per category
            for cat_name, modifiers in categories.items():
                cat_results = []
                for mod in modifiers:
                    # Depending on the modifier, it might make sense to put it before or after.
                    # Usually: "como [keyword]", "curso de [keyword]"
                    # We will append the keyword to the modifier for these.
                    # For "vs", maybe "[keyword] vs". We'll do a simple format:
                    if cat_name == "comparacoes" and mod in ["vs", "ou", "or", "o", "vs"]:
                        query = f"{keyword} {mod}"
                    else:
                        query = f"{mod} {keyword}"
                        
                    suggestions = self._google_suggest(query, lang)
                    cat_results.extend(suggestions)
                
                # Deduplicate and sort
                unique_cat_results = sorted(list(set(cat_results)))
                result["google_autocomplete"][lang][cat_name] = unique_cat_results
                
        print(f"[Audience Intelligence] ✅ Completed intelligence extraction for '{keyword}'")
        return result

    def extract_all(self, keywords: List[str]) -> Dict[str, Any]:
        print(f"[Audience Intelligence] 🚀 Starting extraction for {len(keywords)} keywords...")
        
        master_data = {}
        all_interests = set()
        all_tools = set()
        all_references = set()
        
        for kw in keywords:
            kw_data = self.extract(kw)
            master_data[kw] = kw_data
            
            # Aggregate cross-keyword data from PT for simplicity (or all languages)
            for lang in ["pt", "en", "es"]:
                if lang in kw_data["google_autocomplete"]:
                    # Try to capture interests from "aprendizado" and "rotina"
                    all_interests.update(kw_data["google_autocomplete"][lang].get("aprendizado", []))
                    all_interests.update(kw_data["google_autocomplete"][lang].get("rotina", []))
                    
                    # Tools
                    all_tools.update(kw_data["google_autocomplete"][lang].get("ferramentas", []))
                    
                    # References
                    all_references.update(kw_data["google_autocomplete"][lang].get("referencias", []))
        
        # Sort aggregated lists
        aggregated_data = {
            "keywords_data": master_data,
            "aggregated_interests": sorted(list(all_interests)),
            "aggregated_tools": sorted(list(all_tools)),
            "aggregated_references": sorted(list(all_references))
        }
        
        print(f"[Audience Intelligence] 🎉 Extraction complete for all {len(keywords)} keywords!")
        return aggregated_data

if __name__ == "__main__":
    extractor = AudienceIntelligenceExtractor()
    # test_results = extractor.extract("marketing digital")
    # print(json.dumps(test_results, indent=2, ensure_ascii=False))
