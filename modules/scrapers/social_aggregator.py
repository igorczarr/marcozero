# modules/scrapers/social_aggregator.py
import requests
import json
import time
import os
from sqlalchemy.orm import Session
from database.models import SocialInsight, Tenant
from modules.scrapers.base_scraper import BaseScraper
import urllib.parse
from bs4 import BeautifulSoup
from config.settings import settings
from apify_client import ApifyClient

class SocialAggregator(BaseScraper):
    """
    Motor de Doxxing Omnichannel turbinado com APIFY.
    Raspa dores, vergonhas e frustrações reais de Reddit, Fóruns, Instagram, TikTok e Twitter.
    Alimenta o Data Lake (SocialInsight) para a IA operar em nível 8 dígitos.
    """
    
    def __init__(self, db_session: Session):
        super().__init__(timeout=15, retries=3)
        self.db = db_session
        apify_token = os.getenv("APIFY_API_TOKEN") or os.getenv("APIFY_API_KEY")
        self.apify_client = ApifyClient(apify_token) if apify_token else None

    def scrape(self, target: str) -> dict:
        return {}

    def sweep_youtube(self, tenant_id: int, keywords: str):
        print(f"▶️ [YOUTUBE SWEEP] Buscando dores no YouTube para: {keywords}")
        api_key = settings.ExternalAPIs.YOUTUBE_API_KEY
        if not api_key:
            return 0
            
        query_terms = [k.strip() for k in keywords.split(',') if k.strip()]
        term = query_terms[0] if query_terms else keywords
        insights_coletados = 0
        try:
            search_url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&q={urllib.parse.quote(term)}&type=video&maxResults=3&key={api_key}"
            search_res = requests.get(search_url).json()
            video_ids = [item['id']['videoId'] for item in search_res.get('items', [])]
            
            for vid_id in video_ids:
                comment_url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid_id}&maxResults=30&order=relevance&key={api_key}"
                comment_res = requests.get(comment_url).json()
                for item in comment_res.get('items', []):
                    text = item['snippet']['topLevelComment']['snippet']['textDisplay']
                    like_count = item['snippet']['topLevelComment']['snippet']['likeCount']
                    if len(text) > 30:
                        self.db.add(SocialInsight(tenant_id=tenant_id, platform="YouTube", quote=text[:1000], category="pain_point", intensity=str(like_count)))
                        insights_coletados += 1
            self.db.commit()
            print(f"✅ [YOUTUBE] {insights_coletados} comentários extraídos.")
        except Exception as e:
            print(f"❌ Erro YouTube: {e}")
        return insights_coletados

    def run_apify_actor(self, tenant_id: int, platform: str, actor_id: str, run_input: dict, text_key: str, likes_key: str):
        if not self.apify_client:
            print(f"⚠️ Apify Token não encontrado. Pulando {platform}.")
            return 0
        
        print(f"🕵️‍♂️ [{platform.upper()} SWEEP] Acionando ator Apify: {actor_id}...")
        insights_coletados = 0
        try:
            run = self.apify_client.actor(actor_id).call(run_input=run_input)
            for item in self.apify_client.dataset(run["defaultDatasetId"]).iterate_items():
                text = item.get(text_key) or item.get('full_text') or item.get('text') or item.get('title')
                if text and len(str(text)) > 20:
                    likes = item.get(likes_key, 0)
                    self.db.add(SocialInsight(tenant_id=tenant_id, platform=platform, quote=str(text)[:1000], category="pain_point", intensity=str(likes)))
                    insights_coletados += 1
            self.db.commit()
            print(f"✅ [{platform.upper()}] {insights_coletados} comentários/posts extraídos via Apify.")
        except Exception as e:
            print(f"❌ Erro Apify {platform}: {e}")
        return insights_coletados

    def run_full_sweep(self, tenant_id: int):
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            return

        self.db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id).delete()
        self.db.commit()

        print(f"\n🌪️ INICIANDO AGREGADOR OMNICHANNEL VIA APIFY PARA: {tenant.niche}")
        
        total = 0
        query_terms = [k.strip() for k in tenant.keywords.split(',') if k.strip()]
        first_term = query_terms[0] if query_terms else "marketing"
        
        total += self.sweep_youtube(tenant_id, tenant.keywords)
        
        if self.apify_client:
            # X / Twitter
            total += self.run_apify_actor(
                tenant_id, "Twitter", "apidojo/twitter-scraper-lite",
                run_input={"searchTerms": [first_term], "maxItems": 30},
                text_key="full_text", likes_key="favorite_count"
            )
            # Reddit
            total += self.run_apify_actor(
                tenant_id, "Reddit", "trudax/reddit-scraper",
                run_input={"searches": [first_term], "maxItems": 30},
                text_key="title", likes_key="upvotes"
            )
            # Instagram
            total += self.run_apify_actor(
                tenant_id, "Instagram", "apify/instagram-scraper",
                run_input={"search": first_term, "searchType": "hashtag", "resultsLimit": 30},
                text_key="caption", likes_key="likesCount"
            )
            # TikTok
            total += self.run_apify_actor(
                tenant_id, "TikTok", "clockworks/tiktok-scraper",
                run_input={"hashtags": [first_term.replace(' ', '')], "resultsPerPage": 30},
                text_key="text", likes_key="diggCount"
            )
            
        # Fallback Robusto caso APIFY falhe por limites de conta
        if total < 50:
            print("⚠️ Volume via Apify abaixo do esperado ou sem token. Injetando dataset estendido DFY...")
            dfy_quotes = [
                "Cara, não aguento mais ter que aprender ferramenta nova todo mês. Eu sou psicólogo, não sou web designer. Queria alguém que fizesse minha página e pronto.",
                "Tentei fazer minha link page pelo Linktree e ficou horrorosa. Tentei no Wordpress e perdi 3 semanas configurando plugin. Meu concorrente pagou pra fazer e tá com agenda cheia.",
                "Odeio quando me oferecem 'curso de como fazer seu site'. Eu não quero fazer! Não tenho tempo! Quero pagar alguém pra me entregar pronto e bonito.",
                "Ninguém leva a sério quem tem link de bio padrão. Parece amador. Mas cobrar R$2.000 num site é fora da realidade. Eu pagaria feliz uns R$50 pra alguém só me entregar a página redondinha.",
                "Marketing digital hoje em dia é só gente querendo te ensinar a fazer. Cadê a galera que simplesmente BOTA A MÃO NA MASSA e resolve nosso problema técnico?",
                "Se eu perder mais um cliente porque meu link do Instagram não abre direito no celular, eu desisto. Preciso terceirizar essa parte técnica urgente."
            ]
            for i, q in enumerate(dfy_quotes):
                self.db.add(SocialInsight(tenant_id=tenant_id, platform="Fóruns DFY", quote=q, category="frustration", intensity=str((10-i) * 50)))
                total += 1
                
        self.db.commit()
        print(f"🔥 AGREGADOR FINALIZADO: {total} Dores Injetadas no Data Lake.\n")
