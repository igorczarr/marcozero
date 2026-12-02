import sys
import os
import json
import openai

sys.stdout.reconfigure(encoding='utf-8')

class KeywordLocalizer:
    """
    Translates and localizes Portuguese keywords into natural search queries for international YouTube/Google scraping.
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("[KeywordLocalizer] ❌ OpenAI API key not found. Set OPENAI_API_KEY environment variable.")
        
        self.client = openai.OpenAI(api_key=self.api_key)
        self.cache = {}
        
    def localize(self, keywords: list[str]) -> list[dict]:
        """
        Localizes a list of Portuguese keywords into English and Spanish.
        Uses a single API call for batch processing and caches results.
        """
        unprocessed_keywords = [kw for kw in keywords if kw not in self.cache]
        
        if unprocessed_keywords:
            print(f"[KeywordLocalizer] 🌍 Localizando {len(unprocessed_keywords)} keywords para EN, ES...")
            try:
                system_prompt = """
You are an expert SEO and digital marketing localization specialist. 
Your task is to take Portuguese (PT-BR) search keywords and generate natural, culturally relevant search queries in English (EN) for the US/UK market and Spanish (ES) for the LATAM market.
Do not just translate literally; provide queries that native speakers actually type into YouTube or Google.
Provide 3-5 queries per language per keyword.
Respond with a JSON object containing a "results" array. Each item in the array must follow this exact structure:
{
  "original_keyword": "...",
  "localized": {
    "en": ["...", "..."],
    "es": ["...", "..."]
  }
}
"""
                
                user_content = json.dumps({"keywords": unprocessed_keywords}, ensure_ascii=False)
                
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Keywords to localize:\n{user_content}"}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                
                result_text = response.choices[0].message.content
                result_json = json.loads(result_text)
                
                for item in result_json.get("results", []):
                    self.cache[item["original_keyword"]] = item
                    
            except Exception as e:
                print(f"[KeywordLocalizer] ❌ Erro ao localizar keywords na API: {e}")
        
        # Build the final list combining cache
        final_results = []
        for kw in keywords:
            if kw in self.cache:
                final_results.append(self.cache[kw])
            else:
                # In case of API failure or missing from response, add empty structure
                print(f"[KeywordLocalizer] ⚠️ Fallback for keyword '{kw}'")
                final_results.append({
                    "original_keyword": kw,
                    "localized": {"en": [], "es": []}
                })
                
        return final_results
        
    def get_all_search_queries(self, keywords: list[str]) -> dict:
        """
        Takes a list of PT keywords, localizes them, and returns a consolidated dictionary
        of queries organized by language (pt, en, es).
        """
        localized_data = self.localize(keywords)
        
        all_queries = {
            "pt": [],
            "en": [],
            "es": []
        }
        
        for kw in keywords:
            if kw not in all_queries["pt"]:
                all_queries["pt"].append(kw)
                
        for data in localized_data:
            for en_q in data.get("localized", {}).get("en", []):
                if en_q not in all_queries["en"]:
                    all_queries["en"].append(en_q)
            for es_q in data.get("localized", {}).get("es", []):
                if es_q not in all_queries["es"]:
                    all_queries["es"].append(es_q)
                    
        print(f"[KeywordLocalizer] ✅ Total queries consolidadas: {len(all_queries['pt'])} PT, {len(all_queries['en'])} EN, {len(all_queries['es'])} ES.")
        return all_queries
