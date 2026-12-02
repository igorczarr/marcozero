import os
import sys
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Configuração de Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

from database.connection import SessionLocal, init_db
from database.models import Tenant, Persona, BrandDossier, AudienceIntel

class AudienceIntelWorker:
    """
    O Radar Cultural e de Persona.
    Atua em 4 frentes de estudo para cada Persona:
    1. Conteúdos virais de YouTube (Títulos/Temas de alto tráfego)
    2. Temas Quentes do Momento (Trending)
    3. Temas da Persona (Dores, Desejos, Crenças, Medos)
    4. Interesses Culturais (Filmes, Séries, Marcas, Personagens)
    """

    def __init__(self, api_key=None):
        if not api_key:
            load_dotenv()
            api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key)
        self.db = SessionLocal()

    def _call_openai_json(self, sys_prompt, user_prompt):
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # Usando o modelo forte para inteligência cultural profunda
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"Erro ao chamar OpenAI: {e}")
            return None

    def study_persona(self, tenant_id: int):
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            print(f"❌ Tenant {tenant_id} não encontrado.")
            return

        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        personas = self.db.query(Persona).filter(Persona.tenant_id == tenant_id).all()

        if not personas:
            # Se não houver persona explícita na tabela Persona, criamos uma baseada no nicho
            print(f"⚠️ Nenhuma Persona específica cadastrada para {tenant.name}. Baseando-se no nicho/dossiê.")
            # Dummy persona
            p = Persona(tenant_id=tenant_id, name=tenant.niche or "Público Geral", age_range="25-45")
            self.db.add(p)
            self.db.commit()
            personas = [p]

        dossier_data = dossier.persona_profile if dossier else f"Nicho: {tenant.niche}, Falsa Crença: {tenant.falsa_crenca}"

        print(f"\n🧠 [AudienceIntel] Iniciando varredura cultural para Tenant: {tenant.name}")

        sys_prompt = """Você é o Chefe de Inteligência de Audiência e Pesquisador Chefe de Antropologia Digital.
Seu objetivo é estudar profundamente uma Persona Específica e entregar um relatório estruturado em 4 frentes exatas.
Você tem acesso ao inconsciente coletivo da internet. Pense fora da caixa. Vá nas referências culturais exatas.

Frente 1: YouTube Virais - Quais títulos/conceitos são garantidos de viralizar para eles?
Frente 2: Trending Topics - O que está pegando fogo na cabeça deles AGORA?
Frente 3: Psicologia Profunda - Crenças, medos inconfessáveis e sonhos viscerais.
Frente 4: Referências Culturais - Quais séries assistem? Quais marcas idolatram? Quais personagens admiram?

Retorne OBRIGATORIAMENTE o JSON abaixo:
{
    "youtube_viral": [
        {"topic": "Título ou Conceito Viral", "description": "Por que isso retém essa persona"}
    ],
    "trending_hot": [
        {"topic": "Tema Quente", "description": "Contexto do assunto do momento"}
    ],
    "psychology": [
        {"topic": "Medo/Sonho/Crença Exata", "description": "Explicação profunda"}
    ],
    "cultural_interests": [
        {"topic": "Nome do Filme/Série/Marca/Personagem", "description": "Como essa referência se conecta à narrativa deles"}
    ]
}"""

        for persona in personas:
            print(f"  ➡️ Estudando a Persona: {persona.name} ({persona.age_range})")
            
            user_prompt = f"""
            MARCA / CONTEXTO: {tenant.name}
            DOSSIÊ DA MARCA: {json.dumps(dossier_data, ensure_ascii=False)}
            
            DADOS DA PERSONA A SER ESTUDADA:
            Nome/Perfil: {persona.name}
            Idade: {persona.age_range}
            
            Gere o estudo completo das 4 Frentes.
            """

            result = self._call_openai_json(sys_prompt, user_prompt)
            if not result:
                continue

            # Inserir no banco de dados na tabela AudienceIntel
            inserted_count = 0
            
            # 1. YouTube Virais
            for item in result.get("youtube_viral", []):
                intel = AudienceIntel(tenant_id=tenant_id, intel_type="youtube_viral", topic=item["topic"], description=item["description"], source="ai_study")
                self.db.add(intel)
                inserted_count += 1
                
            # 2. Trending
            for item in result.get("trending_hot", []):
                intel = AudienceIntel(tenant_id=tenant_id, intel_type="trending", topic=item["topic"], description=item["description"], source="ai_study")
                self.db.add(intel)
                inserted_count += 1
                
            # 3. Psicologia (belief, fear, dream)
            for item in result.get("psychology", []):
                intel = AudienceIntel(tenant_id=tenant_id, intel_type="psychology", topic=item["topic"], description=item["description"], source="ai_study")
                self.db.add(intel)
                inserted_count += 1
                
            # 4. Cultural
            for item in result.get("cultural_interests", []):
                intel = AudienceIntel(tenant_id=tenant_id, intel_type="cultural_ref", topic=item["topic"], description=item["description"], source="ai_study")
                self.db.add(intel)
                inserted_count += 1

            self.db.commit()
            print(f"  ✅ {inserted_count} novos insights de audiência mapeados e injetados no Córtex!")

    def process_all_tenants(self):
        tenants = self.db.query(Tenant).all()
        for t in tenants:
            self.study_persona(t.id)
            time.sleep(2) # Rate limit

    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    init_db()
    worker = AudienceIntelWorker()
    worker.process_all_tenants()
    worker.fechar_conexao()
    print("\n🏁 [AudienceIntel] Estudo de todas as personas concluído com sucesso!")
