# modules/swipefile/swipefile_analyzer.py
"""
SWIPE FILE ANALYZER - O Ficheiro de Inteligencia de Copy
=========================================================
Le CADA PDF do Swipe File, envia para a OpenAI, extrai tags estruturadas
(nicho, produto, oferta, framework, gatilhos, etc.) e ao final sintetiza
um Checklist de 50 itens para validacao de copy nivel 8 digitos.

Saidas:
  - swipefile_catalog.json  (catalogo tagueado de cada copy)
  - checklist_8_digitos.json (50 itens SIM/NAO, minimo 45/50)
"""

import sys
import os
import json
import glob
import time
import fitz  # PyMuPDF
from dotenv import load_dotenv
from openai import OpenAI

# Ajuste de PATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SWIPEFILE_DIR = os.path.join(BASE_DIR, "database", "swipefile")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extrai todo o texto de um arquivo PDF usando PyMuPDF."""
    text = ""
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text("text") + "\n\n"
        doc.close()
    except Exception as e:
        print(f"  [ERRO] Falha ao ler PDF {os.path.basename(pdf_path)}: {e}")
    return text.strip()


class SwipeFileAnalyzer:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY nao encontrada no .env")
        self.client = OpenAI(api_key=api_key)
        self.catalog = []
        self.all_lessons = []
        self.all_triggers = []
        self.all_frameworks = []
        self.all_conversion_elements = []

    def _call_openai_json(self, system_prompt: str, user_prompt: str, retries: int = 2) -> dict:
        """Chama a OpenAI e forca retorno JSON."""
        for attempt in range(retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.2,
                    response_format={"type": "json_object"}
                )
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                if attempt < retries:
                    print(f"    [RETRY {attempt+1}] Erro na OpenAI: {e}. Tentando novamente em 3s...")
                    time.sleep(3)
                else:
                    print(f"    [FALHA] Erro definitivo na OpenAI: {e}")
                    return {}

    def _call_openai_text(self, system_prompt: str, user_prompt: str) -> str:
        """Chama a OpenAI e retorna texto puro."""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"    [FALHA] Erro na OpenAI (text): {e}")
            return ""

    def analyze_single_copy(self, filename: str, category: str, text: str) -> dict:
        """Analisa UMA copy individual via OpenAI e retorna as tags."""
        # Limitamos o texto para nao estourar tokens (primeiros 6000 chars sao suficientes para analise)
        sample = text[:6000]

        sys_prompt = """Voce e um Copy Chief de 8 digitos e analista de Direct Response Copywriting.
Sua funcao e dissecar pecas de copy profissionais e extrair a inteligencia tatica por tras delas.
Retorne APENAS um JSON valido seguindo o schema exato solicitado. Sem conversa."""

        user_prompt = f"""Analise esta peca de copywriting profissional.

ARQUIVO: {filename}
CATEGORIA DO SWIPE FILE: {category}

TEXTO DA COPY:
{sample}

Retorne este JSON EXATO:
{{
  "title": "Titulo ou headline principal identificada na copy",
  "niche": "Nicho (Financas, Saude, Marketing Digital, Relacionamentos, Educacao, Tecnologia, etc.)",
  "product_type": "Tipo de produto vendido (Newsletter, Curso, Servico, SaaS, Suplemento, Livro, Software, Consultoria, etc.)",
  "offer_type": "Tipo de oferta (Front-End, Tripwire, Core Offer, Upsell, Downsell, Lead Magnet, Free+Shipping)",
  "awareness_level": "Nivel de consciencia de Schwartz atacado (Unaware, Problem Aware, Solution Aware, Product Aware, Most Aware)",
  "framework": "Framework estrutural principal (PAS, AIDA, Heros Journey, Story-Lesson-Pitch, Us vs Them, Before-After-Bridge, Star-Story-Solution, Soap Opera Sequence, etc.)",
  "primary_emotion": "Emocao dominante explorada (Medo, Ganancia, Vergonha, Raiva, Esperanca, Curiosidade, Inveja, Urgencia)",
  "secondary_emotion": "Segunda emocao mais presente",
  "psychological_triggers": ["Gatilho 1", "Gatilho 2", "Gatilho 3"],
  "big_idea": "A Grande Ideia da copy resumida em 1 frase",
  "unique_mechanism": "O Mecanismo Unico vendido (o que diferencia esta oferta de todas as outras)",
  "hook_type": "Tipo de gancho usado no lead (Pergunta Provocativa, Declaracao Chocante, Historia Pessoal, Dado Estatistico, Previsao, Analogia, Inimigo Comum, Confissao)",
  "conversion_elements": ["Elemento de conversao 1", "Elemento 2", "Elemento 3"],
  "risk_reversal": "Tipo de garantia ou reversao de risco usada",
  "cta_style": "Estilo do CTA (Escassez, Urgencia Temporal, Exclusividade, Logica, Emocional)",
  "estimated_revenue_tier": "Faixa estimada de faturamento (6, 7 ou 8 digitos)",
  "key_lessons": ["Licao 1 extraida", "Licao 2 extraida", "Licao 3 extraida"],
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
}}"""

        return self._call_openai_json(sys_prompt, user_prompt)

    def run_phase1_analysis(self):
        """Fase 1: Extrai e analisa CADA PDF do Swipe File."""
        print("\n" + "="*70)
        print("  FASE 1: ANALISE INDIVIDUAL DE CADA COPY DO SWIPE FILE")
        print("="*70)

        pdf_files = glob.glob(os.path.join(SWIPEFILE_DIR, "**", "*.pdf"), recursive=True)
        if not pdf_files:
            print("[ERRO] Nenhum PDF encontrado!")
            return

        # Deduplica PDFs com mesmo nome base (existem copias (1), (2))
        seen = set()
        unique_pdfs = []
        for p in pdf_files:
            base = os.path.basename(p)
            # Remove sufixos de duplicata tipo (1), (2)
            clean_name = base
            for suffix in ["(1)", "(2)", "(3)"]:
                clean_name = clean_name.replace(suffix, "")
            clean_name = clean_name.strip()
            if clean_name not in seen:
                seen.add(clean_name)
                unique_pdfs.append(p)

        total = len(unique_pdfs)
        print(f"  Total de PDFs unicos encontrados: {total}")
        print(f"  (Duplicatas removidas: {len(pdf_files) - total})")
        print("-"*70)

        for idx, pdf_path in enumerate(unique_pdfs):
            filename = os.path.basename(pdf_path)
            category = os.path.basename(os.path.dirname(pdf_path))

            print(f"\n  [{idx+1}/{total}] Analisando: {filename}")
            print(f"           Categoria: {category}")

            text = extract_text_from_pdf(pdf_path)
            if not text or len(text) < 50:
                print(f"           [SKIP] PDF vazio ou muito curto ({len(text)} chars)")
                continue

            analysis = self.analyze_single_copy(filename, category, text)

            if analysis:
                analysis["source_file"] = filename
                analysis["source_category"] = category
                analysis["source_path"] = pdf_path
                analysis["text_length"] = len(text)
                self.catalog.append(analysis)

                # Agrega para a Fase 2
                self.all_lessons.extend(analysis.get("key_lessons", []))
                self.all_triggers.extend(analysis.get("psychological_triggers", []))
                self.all_frameworks.append(analysis.get("framework", ""))
                self.all_conversion_elements.extend(analysis.get("conversion_elements", []))

                big_idea = analysis.get("big_idea", "N/A")
                print(f"           Big Idea: {big_idea[:80]}...")
                print(f"           Framework: {analysis.get('framework', 'N/A')}")
                print(f"           Nicho: {analysis.get('niche', 'N/A')}")
                print(f"           Tags: {analysis.get('tags', [])}")
            else:
                print(f"           [FALHA] Nao foi possivel analisar esta copy.")

            # Rate limiting gentil
            if (idx + 1) % 5 == 0:
                print(f"\n  --- Pausa de 2s para rate limiting (processados {idx+1}/{total}) ---")
                time.sleep(2)

        print(f"\n  FASE 1 CONCLUIDA: {len(self.catalog)} copys analisadas com sucesso.")

    def run_phase2_checklist(self):
        """Fase 2: Sintetiza TODOS os aprendizados em um Checklist de 50 itens."""
        print("\n" + "="*70)
        print("  FASE 2: SINTESE DO CHECKLIST 8 DIGITOS (50 ITENS)")
        print("="*70)

        # Monta o dossie agregado
        unique_lessons = list(set(self.all_lessons))[:60]
        unique_triggers = list(set(self.all_triggers))[:30]
        unique_frameworks = list(set(f for f in self.all_frameworks if f))[:15]
        unique_elements = list(set(self.all_conversion_elements))[:40]

        # Extrai exemplos de big ideas e mecanismos unicos
        big_ideas = [c.get("big_idea", "") for c in self.catalog if c.get("big_idea")][:20]
        mechanisms = [c.get("unique_mechanism", "") for c in self.catalog if c.get("unique_mechanism")][:20]
        hooks = [c.get("hook_type", "") for c in self.catalog if c.get("hook_type")][:15]

        sys_prompt = """Voce e o Diretor de Copy de uma agencia que fatura 8 digitos.
Voce acabou de estudar dezenas de copys vencedoras e agora precisa criar
o checklist definitivo para avaliar se uma peca de copy esta pronta para ir ao ar.

Retorne APENAS um JSON valido com o schema solicitado."""

        user_prompt = f"""Baseado na analise profunda de {len(self.catalog)} pecas de copywriting
que faturam entre 7 e 8 digitos, crie um CHECKLIST DE VALIDACAO com EXATAMENTE 50 itens.

DADOS AGREGADOS DA ANALISE:

LICOES EXTRAIDAS DAS COPYS VENCEDORAS:
{json.dumps(unique_lessons, ensure_ascii=False)}

GATILHOS PSICOLOGICOS MAIS USADOS:
{json.dumps(unique_triggers, ensure_ascii=False)}

FRAMEWORKS ESTRUTURAIS IDENTIFICADOS:
{json.dumps(unique_frameworks, ensure_ascii=False)}

ELEMENTOS DE CONVERSAO RECORRENTES:
{json.dumps(unique_elements, ensure_ascii=False)}

EXEMPLOS DE BIG IDEAS QUE FUNCIONARAM:
{json.dumps(big_ideas, ensure_ascii=False)}

MECANISMOS UNICOS IDENTIFICADOS:
{json.dumps(mechanisms, ensure_ascii=False)}

TIPOS DE HOOKS MAIS EFICAZES:
{json.dumps(hooks, ensure_ascii=False)}

Retorne este JSON EXATO:
{{
  "checklist_name": "Checklist 8 Digitos - Validacao de Copy",
  "total_items": 50,
  "minimum_to_pass": 45,
  "categories": [
    {{
      "category_name": "Nome da Categoria (ex: Headline & Lead)",
      "items": [
        {{
          "id": 1,
          "question": "Pergunta SIM/NAO objetiva para validar a copy",
          "weight": "CRITICO ou IMPORTANTE ou BONUS",
          "rationale": "Por que este item e obrigatorio baseado nas copys analisadas"
        }}
      ]
    }}
  ],
  "methodology_note": "Explicacao breve de como este checklist foi derivado das copys analisadas"
}}

REGRAS:
- Exatamente 50 itens no total distribuidos nas categorias.
- Cada item deve ser uma pergunta SIM/NAO objetiva.
- Itens CRITICOS (se falhar, a copy e reprovada automaticamente).
- O checklist deve cobrir: Headline, Lead/Hook, Storytelling, Mecanismo Unico, Oferta, Prova Social, Urgencia/Escassez, CTA, Objecoes, Fluxo Emocional.
- Baseie-se EXCLUSIVAMENTE nas licoes e padroes extraidos das copys acima."""

        print("  Sintetizando checklist a partir dos aprendizados de todas as copys...")
        checklist = self._call_openai_json(sys_prompt, user_prompt)

        if checklist:
            print(f"  Checklist gerado: {checklist.get('total_items', '?')} itens")
            print(f"  Minimo para aprovacao: {checklist.get('minimum_to_pass', '?')}/50")
        else:
            print("  [FALHA] Nao foi possivel gerar o checklist.")

        return checklist

    def run_phase3_output(self, checklist: dict):
        """Fase 3: Salva os artefatos finais."""
        print("\n" + "="*70)
        print("  FASE 3: EXPORTANDO ARTEFATOS FINAIS")
        print("="*70)

        os.makedirs(OUTPUT_DIR, exist_ok=True)

        # 1. Catalogo tagueado
        catalog_path = os.path.join(OUTPUT_DIR, "swipefile_catalog.json")
        with open(catalog_path, "w", encoding="utf-8") as f:
            json.dump(self.catalog, f, ensure_ascii=False, indent=2)
        print(f"  [OK] Catalogo salvo: {catalog_path}")
        print(f"       Total de copys catalogadas: {len(self.catalog)}")

        # 2. Checklist
        checklist_path = os.path.join(OUTPUT_DIR, "checklist_8_digitos.json")
        with open(checklist_path, "w", encoding="utf-8") as f:
            json.dump(checklist, f, ensure_ascii=False, indent=2)
        print(f"  [OK] Checklist salvo: {checklist_path}")

        # 3. Estatisticas
        print("\n  --- ESTATISTICAS DO SWIPE FILE ---")
        niches = {}
        frameworks = {}
        emotions = {}
        for c in self.catalog:
            n = c.get("niche", "Desconhecido")
            niches[n] = niches.get(n, 0) + 1
            f = c.get("framework", "Desconhecido")
            frameworks[f] = frameworks.get(f, 0) + 1
            e = c.get("primary_emotion", "Desconhecida")
            emotions[e] = emotions.get(e, 0) + 1

        print(f"\n  Distribuicao por NICHO:")
        for k, v in sorted(niches.items(), key=lambda x: x[1], reverse=True):
            print(f"    {k}: {v} copys")

        print(f"\n  Distribuicao por FRAMEWORK:")
        for k, v in sorted(frameworks.items(), key=lambda x: x[1], reverse=True):
            print(f"    {k}: {v} copys")

        print(f"\n  Distribuicao por EMOCAO PRIMARIA:")
        for k, v in sorted(emotions.items(), key=lambda x: x[1], reverse=True):
            print(f"    {k}: {v} copys")

    def run(self):
        """Executa o pipeline completo."""
        print("\n" + "#"*70)
        print("  SWIPE FILE ANALYZER - FICHEIRO DE INTELIGENCIA DE COPY")
        print("  Motor: OpenAI GPT-4o-mini | Alvo: 282 PDFs | 16 Categorias")
        print("#"*70)

        self.run_phase1_analysis()
        checklist = self.run_phase2_checklist()
        self.run_phase3_output(checklist)

        print("\n" + "#"*70)
        print("  ANALISE COMPLETA!")
        print(f"  Copys analisadas: {len(self.catalog)}")
        print(f"  Checklist: 50 itens (minimo 45/50 para aprovacao)")
        print(f"  Artefatos em: {OUTPUT_DIR}")
        print("#"*70 + "\n")


if __name__ == "__main__":
    analyzer = SwipeFileAnalyzer()
    analyzer.run()
