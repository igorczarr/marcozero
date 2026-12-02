import os
import sys
import fitz  # PyMuPDF
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from database.connection import SessionLocal, init_db
from database.models import SwipeAsset, CognitiveAutopsy, ContentScript, Tenant
from modules.taxonomy import get_taxonomy_prompt

SWIPEFILE_DIR = os.path.join(BASE_DIR, "database", "swipefile")

def extract_text(file_path):
    if file_path.endswith('.pdf'):
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text() + "\n"
            return text
        except Exception as e:
            print(f"Erro ao ler PDF {file_path}: {e}")
            return ""
    elif file_path.endswith('.txt'):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    return ""

def process_file_with_ai(client, text, filename):
    taxonomy_rules = get_taxonomy_prompt()
    
    sys_prompt = f"""Você é um Copywriter Sênior de Elite, Diretor Criativo e Mestre em Engenharia Reversa Textual.
Sua missão:
1. Ler a carta FRASE POR FRASE e mapear a ANATOMIA PROFUNDA da retenção.
2. Extrair a "Engenharia Dinâmica" e taguear a intenção da carta usando ESTRITAMENTE as tags listadas na taxonomia fornecida.
3. Derivar 5 (CINCO) SCRIPTS ORGÂNICOS de alta retenção. Os scripts devem variar entre Reels, Carrosséis e Legendas (Static).
4. Taguear CADA script com até 3 intent_tags ESTRITAMENTE baseadas na taxonomia.

{taxonomy_rules}

Retorne OBRIGATORIAMENTE um JSON EXATO no seguinte schema:
{{
    "big_idea": "A grande tese ou mecanismo da carta",
    "core_emotion": "Emoção primária operante",
    "structural_framework": "O nome que você dá para essa Engenharia Dinâmica",
    "intent_tags": ["TAG_EXATA_1", "TAG_EXATA_2"],
    "psychological_triggers": [
        "Frase a Frase - Bloco 1: O que foi feito e por que gera retenção",
        "Bloco 2: Como a tensão/curiosidade aumenta"
    ],
    "scripts": [
        {{
            "format_type": "reel",
            "hook": "A frase de 3 segundos",
            "script_body": "O desenvolvimento do script",
            "cta": "Chamada visceral",
            "intent_tags": ["TAG_EXATA_1", "TAG_EXATA_2"]
        }}
    ]
}}"""

    # Evita que o prompt fique massivo e quebre o GPT limit (limitando text a ~40.000 chars)
    text_limpo = text[:50000]

    user_prompt = f"CARTA BRUTA (Arquivo: {filename}):\n\n{text_limpo}\n\nAnalise profundamente, frase a frase. Defina a engenharia e entregue os 5 scripts orgânicos."

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.4,
            response_format={"type": "json_object"},
            max_tokens=6000
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Erro na IA: {e}")
        return None

def main():
    load_dotenv()
    init_db()
    db = SessionLocal()
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("\n🚀 Iniciando INGESTÃO MASSIVA de PDFs do Swipe File...")
    
    arquivos_encontrados = []
    for root, dirs, files in os.walk(SWIPEFILE_DIR):
        for file in files:
            if file.lower().endswith(('.pdf', '.txt')):
                arquivos_encontrados.append(os.path.join(root, file))

    print("📂 Encontrados {} arquivos legíveis (PDF/TXT) no diretório.".format(len(arquivos_encontrados)))

    primeiro_tenant = db.query(Tenant).first()
    if not primeiro_tenant:
        print("❌ ERRO CRÍTICO: Nenhum Tenant encontrado no banco de dados. Crie um Tenant antes de gerar scripts.")
        return
    tenant_id_ativo = primeiro_tenant.id

    # Processar cada arquivo
    for count, filepath in enumerate(arquivos_encontrados, 1):
        filename = os.path.basename(filepath)
        print(f"\n[{count}/{len(arquivos_encontrados)}] 📖 Estudando: {filename}")

        # Checa se já existe no banco
        existe = db.query(SwipeAsset).filter(SwipeAsset.original_url == filepath).first()
        if existe:
            print(f"  ⏭️ Já mapeado anteriormente. Pulando.")
            continue

        texto_bruto = extract_text(filepath)
        if not texto_bruto or len(texto_bruto.strip()) < 50:
            print(f"  ⚠️ Arquivo vazio ou ilegível.")
            continue

        print(f"  🧠 Enviando para Disseccação Sênior OpenAI...")
        ai_data = process_file_with_ai(client, texto_bruto, filename)
        
        if not ai_data:
            print("  ❌ Falha ao processar com IA.")
            continue

        try:
            # 1. Salvar o Swipe Asset
            asset = SwipeAsset(
                source_id=1,
                tenant_id=tenant_id_ativo,  # Usar o tenant dinamico
                asset_type="PDF Swipe File",
                title_or_hook=f"Laboratório PDF: {filename}",
                clean_content=texto_bruto[:15000], # Salva um trecho
                original_url=filepath,
                intent_tags=ai_data.get("intent_tags", [])
            )
            db.add(asset)
            db.commit()

            # 2. Salvar a Autopsia (Engenharia deduzida)
            autopsy = CognitiveAutopsy(
                asset_id=asset.id,
                big_idea=ai_data.get("big_idea", ""),
                core_emotion=ai_data.get("core_emotion", ""),
                structural_framework=ai_data.get("structural_framework", ""),
                psychological_triggers=ai_data.get("psychological_triggers", [])
            )
            db.add(autopsy)
            db.commit()

            # 3. Salvar os 5 Scripts Forjados
            scripts_list = ai_data.get("scripts", [])
            for script in scripts_list:
                # Tratamento de segurança caso a IA retorne script_body como lista (evitando erro de array literals do postgres)
                script_body = script.get("script_body", "")
                if isinstance(script_body, list):
                    import json
                    script_body = json.dumps(script_body, ensure_ascii=False)
                    
                s = ContentScript(
                    tenant_id=tenant_id_ativo,
                    autopsy_id=autopsy.id,
                    format_type=script.get("format_type", "unknown"),
                    hook=script.get("hook", ""),
                    script_body=script_body,
                    cta=script.get("cta", ""),
                    retention_framework=ai_data.get("structural_framework", ""),
                    intent_tags=script.get("intent_tags", []),
                    source_tag=filename,
                    status="vault"
                )
                db.add(s)
            db.commit()

            print(f"  ✅ Anatomia gravada. +{len(scripts_list)} Scripts forjados para o Vault.")
        except Exception as e:
            db.rollback()
            print(f"  ❌ Erro ao salvar no banco de dados: {e}")

        # Rate Limit
        time.sleep(2)

    db.close()
    print("\n🏆 Processamento massivo de PDFs CONCLUÍDO. O Vault está repleto de scripts novos.")

if __name__ == "__main__":
    main()
