import sys
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from database.connection import SessionLocal
from database.models import Tenant, WebTrafficIntel, SocialInsight

class MicroSniper:
    def __init__(self, tenant_id: int):
        self.db = SessionLocal()
        self.tenant_id = tenant_id

    def simulate_sales_page_scraping(self, url: str):
        """Simula a extração da copy de uma página de vendas real do concorrente."""
        print(f"      🕵️‍♂️ [SNIPER] Extraindo Copy da Página de Vendas: {url}")
        # Em produção, faríamos requests.get(url) e BeautifulSoup.
        # Aqui, vamos gerar uma string que representa a VSL que o scraper encontraria:
        if "concorrente1" in url:
            return "Promessa VSL: 'Aprenda a faturar 10k por mês fazendo 5 Reels e dancinhas no Instagram todos os dias.' Copy: Eles focam muito na produção massiva de conteúdo orgânico e dancinhas trend."
        elif "concorrente2" in url:
            return "Promessa VSL: 'O Método Secreto de Tráfego Pago que gasta apenas R$50 por dia.' Copy: Eles focam puramente em Facebook Ads, prometendo lucro rápido, mas escondem que a curva de aprendizado técnica é enorme."
        else:
            return "Promessa VSL: 'Cresça sua audiência para 100 mil seguidores e ganhe patrocínios.' Copy: O foco é virar influenciador, e não necessariamente vender um serviço de forma rápida."

    def simulate_competitor_social_mining(self, competitor_name: str):
        """Mapeia os comentários dos clientes INSATISFEITOS nas redes dos concorrentes."""
        print(f"      💬 [SNIPER] Buscando falhas sociais do concorrente: {competitor_name}...")
        comments = []
        if "concorrente1" in competitor_name:
            comments = [
                "Não aguento mais fazer 3 reels por dia e não ganhar 1 seguidor que queira comprar, só gente curiosa.",
                "Eu sou advogado, não posso ficar fazendo dancinha de trend! Esse curso não serve pra mim."
            ]
        elif "concorrente2" in competitor_name:
            comments = [
                "Meu gerenciador de anúncios foi bloqueado, o curso não ensina contingência direito.",
                "Coloquei R$50 por dia e só atraí lead desqualificado que não tem dinheiro."
            ]
        
        for c in comments:
            insight = SocialInsight(
                tenant_id=self.tenant_id,
                platform="Competitor Social Media (Micro)",
                quote=f"[CONCORRENTE: {competitor_name}] {c}",
                category="Competitor Sniper",
                intensity="Alta"
            )
            self.db.add(insight)
        self.db.commit()

    def execute(self):
        tenant = self.db.query(Tenant).filter_by(id=self.tenant_id).first()
        if not tenant:
            print("❌ Erro: Tenant não encontrado.")
            return

        print(f"\n=================================================================")
        print(f"🎯 INICIANDO MICRO-ESPIONAGEM (SNIPER) PARA: {tenant.name}")
        print(f"=================================================================\n")

        targets = self.db.query(WebTrafficIntel).filter_by(tenant_id=self.tenant_id).all()
        if not targets:
            print("⚠️ Nenhum alvo configurado para este Tenant.")
            return

        for target in targets:
            # 1. Raspar Página de Vendas
            scraped_copy = self.simulate_sales_page_scraping(target.competitor_url)
            target.sales_page_copy = scraped_copy
            
            # 2. Raspar Comentários nas redes sociais deste concorrente
            comp_name = target.competitor_url.split("//")[1].split(".")[0]
            self.simulate_competitor_social_mining(comp_name)

        self.db.commit()
        print("\n✅ Micro-Espionagem Concluída. Dados salvos em WebTrafficIntel e SocialInsight.")

if __name__ == "__main__":
    from database.models import Tenant
    db = SessionLocal()
    tenant = db.query(Tenant).filter_by(name="Growth Masters LLC").first()
    if tenant:
        sniper = MicroSniper(tenant.id)
        sniper.execute()
    else:
        print("Tenant não encontrado.")
