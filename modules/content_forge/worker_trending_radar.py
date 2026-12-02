import sys
import os
import json
import time
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import Tenant, AudienceIntel, TrendInsight
from modules.analytics.ai_engine import AIEngine

class ContentTrendingRadar:
    """
    O Radar de Cultura (Fase 2)
    Rastreia trending topics específicos do nicho e salva no AudienceIntel com data de expiração.
    Nota: Integrado com a tabela TrendInsight já populada pelo HighPerformanceRadar (Scrapers Apify).
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine(openai_api_key)

    def scan_all_fronts(self, tenant_id: int) -> bool:
        """Pega as trends recentes de TrendInsight e as consolida/filtra como AudienceIntel."""
        print(f"\n[TREND RADAR] ========================================================")
        print(f"[TREND RADAR] INICIANDO MAPEAMENTO DE CULTURA - Tenant {tenant_id}")
        print(f"[TREND RADAR] ========================================================\n")
        
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            print("    ❌ Tenant não encontrado.")
            return False

        # Pega as trends dos últimos 3 dias que o sistema base já coletou
        three_days_ago = datetime.now(timezone.utc) - timedelta(days=3)
        recent_trends = self.db.query(TrendInsight).filter(
            TrendInsight.tenant_id == tenant_id,
            TrendInsight.created_at >= three_days_ago
        ).all()
        
        if not recent_trends:
            print("    ⚠️ Nenhuma trend recente encontrada no banco de dados base (TrendInsight).")
            # Em produção, aqui seria o local de disparar a Task do Apify, se ainda não rodou.
            # Como a arquitetura prevê que o HighPerformanceRadar roda via cronjob/scheduler, nós
            # apenas consumimos e curamos os dados aqui para o formato do Content Forge.
            return False
            
        trends_data = [{"topic": t.topic, "category": t.category, "heat": t.heat} for t in recent_trends]
        
        sys_prompt = """Você é um Especialista em Trend Hijacking e Criador de Conteúdo Viral.
        Sua missão é analisar uma lista de Trending Topics brutos capturados na internet, filtrar o lixo, e formatar os assuntos mais quentes e úteis que podem ser 'sequestrados' pela marca para gerar conteúdo.
        
        Assuntos úteis são aqueles que têm conexão tangencial com o nicho ou são memes/assuntos pop tão grandes que servem como ótimos ganchos iniciais (Pattern Interrupt).
        """
        
        user_prompt = f"""
        NICHO DO CLIENTE: {tenant.niche}
        TRENDING TOPICS BRUTOS (Últimos 3 dias):
        {json.dumps(trends_data, ensure_ascii=False)}
        
        Quais dessas trends são usáveis para criação de conteúdo HOJE?
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "intel": [
                {{
                    "intel_type": "trending",
                    "topic": "O nome da trend (Ex: Treta XYZ, Novo Filme, Meme do momento)",
                    "description": "Como exatamente o cliente pode usar essa trend para criar um gancho e linkar com o seu nicho.",
                    "relevance_score": 85
                }}
            ]
        }}
        """
        
        print(f"    📡 Analisando {len(trends_data)} trends brutas via IA para o nicho de {tenant.niche}...")
        try:
            result = self.ai._call_json_agent(user_prompt, sys_prompt, role="trends", temperature=0.5)
        except Exception as e:
            print(f"    ❌ Erro na IA: {e}")
            return False
            
        if not result or "intel" not in result:
            print("    ⚠️ Falha ao obter JSON da IA.")
            return False
            
        # Limpar trends antigas expiradas ou anteriores geradas por 'scraping'
        now = datetime.now(timezone.utc)
        self.db.query(AudienceIntel).filter(
            AudienceIntel.tenant_id == tenant_id, 
            AudienceIntel.intel_type == 'trending'
        ).delete()
        
        sucessos = 0
        for item in result["intel"]:
            try:
                new_intel = AudienceIntel(
                    tenant_id=tenant_id,
                    intel_type="trending",
                    topic=item.get("topic", "Sem tópico"),
                    description=item.get("description", ""),
                    source="scraping",
                    relevance_score=item.get("relevance_score", 50),
                    expires_at=now + timedelta(days=7) # Trends morrem rápido
                )
                self.db.add(new_intel)
                sucessos += 1
            except Exception as e:
                print(f"    ❌ Erro ao salvar trend: {e}")
                
        self.db.commit()
        print(f"    ✅ {sucessos} trends letais armadas e prontas para uso.")
        print(f"\n[TREND RADAR] ========================================================")
        print(f"[TREND RADAR] VARREDURA CONCLUÍDA")
        print(f"[TREND RADAR] ========================================================\n")
        return True

    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    worker = ContentTrendingRadar(OPENAI_API_KEY)
    worker.scan_all_fronts(tenant_id=1)
    worker.fechar_conexao()
