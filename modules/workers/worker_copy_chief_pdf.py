# modules/workers/worker_copy_chief_pdf.py
"""
COPY CHIEF PDF WORKER v2.0 - Pipeline Integrado
=================================================
Consome o catalogo tagueado do Swipe File, cruza com o perfil do cliente,
gera VSL + Long Sales Letter + Anuncios, valida com Checklist 50 itens,
e exporta tudo em PDF legivel com suporte Unicode.
"""

import sys
import os
import json
from fpdf import FPDF
from dotenv import load_dotenv
from openai import OpenAI

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


class CampaignPDF(FPDF):
    """PDF com suporte Unicode via fonte TTF do sistema."""

    def __init__(self):
        super().__init__()
        # Registra fonte Arial TTF para suporte a caracteres acentuados
        self.add_font("ArialUni", "", "C:/Windows/Fonts/arial.ttf", uni=True)
        self.add_font("ArialUni", "B", "C:/Windows/Fonts/arialbd.ttf", uni=True)
        self.add_font("ArialUni", "I", "C:/Windows/Fonts/ariali.ttf", uni=True)

    def header(self):
        self.set_font("ArialUni", "B", 16)
        self.set_text_color(30, 30, 30)
        self.cell(0, 12, "Campanha de Vendas — Copy Chief 8 Dígitos", new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("ArialUni", "I", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, "Gerado pelo Orion Social Suite | Serviço DFY Link Pages — R$ 50,00", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(6)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Página {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("ArialUni", "B", 14)
        self.set_text_color(20, 60, 120)
        self.set_fill_color(230, 240, 255)
        self.multi_cell(0, 10, title, fill=True)
        self.ln(3)

    def section_subtitle(self, subtitle):
        self.set_font("ArialUni", "B", 11)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, subtitle, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("ArialUni", "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, text)
        self.ln(4)

    def highlight_box(self, text):
        self.set_font("ArialUni", "B", 10)
        self.set_text_color(0, 80, 0)
        self.set_fill_color(240, 255, 240)
        self.multi_cell(0, 7, text, fill=True)
        self.ln(3)


class CopyChiefPDFWorker:
    def __init__(self):
        load_dotenv()
        self.db = SessionLocal()
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key)
        self.catalog = []
        self.checklist = {}

    def _call_openai(self, system_prompt, user_prompt, temperature=0.5):
        """Chama a OpenAI e retorna texto."""
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=4096
        )
        return response.choices[0].message.content

    def _call_openai_json(self, system_prompt, user_prompt, temperature=0.3):
        """Chama a OpenAI e retorna JSON."""
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

    def load_intelligence(self):
        """Carrega o catalogo tagueado e o checklist."""
        catalog_path = os.path.join(OUTPUT_DIR, "swipefile_catalog.json")
        checklist_path = os.path.join(OUTPUT_DIR, "checklist_8_digitos.json")

        with open(catalog_path, "r", encoding="utf-8") as f:
            self.catalog = json.load(f)
        print(f"  [OK] Catalogo carregado: {len(self.catalog)} copys tagueadas.")

        with open(checklist_path, "r", encoding="utf-8") as f:
            self.checklist = json.load(f)
        print(f"  [OK] Checklist carregado: {self.checklist.get('total_items', '?')} itens.")

    def find_best_references(self, niche_keywords, product_type_keywords, limit=8):
        """Cruza o catalogo com o perfil do cliente para encontrar as melhores referencias."""
        scored = []
        for entry in self.catalog:
            score = 0
            niche = (entry.get("niche", "") or "").lower()
            product = (entry.get("product_type", "") or "").lower()
            tags = [t.lower() for t in entry.get("tags", [])]
            framework = (entry.get("framework", "") or "").lower()
            tier = entry.get("estimated_revenue_tier", "6")

            for kw in niche_keywords:
                if kw.lower() in niche or kw.lower() in " ".join(tags):
                    score += 3
            for kw in product_type_keywords:
                if kw.lower() in product or kw.lower() in " ".join(tags):
                    score += 5
            if tier == "8":
                score += 4
            elif tier == "7":
                score += 2
            # Preferir frameworks variados
            if "story" in framework or "pas" in framework:
                score += 1

            if score > 0:
                scored.append((score, entry))

        scored.sort(key=lambda x: x[0], reverse=True)
        best = [e for _, e in scored[:limit]]

        # Se nao temos referencias diretas, pega os top por tier
        if len(best) < 3:
            tier8 = [e for e in self.catalog if e.get("estimated_revenue_tier") == "8"][:limit]
            best = tier8

        return best

    def generate_campaign(self, tenant_id: int):
        """Pipeline completo: carregar dados, gerar copy, validar, exportar PDF."""
        print("\n" + "#" * 70)
        print("  COPY CHIEF v2.0 — CAMPANHA INTEGRADA COM SWIPE FILE + CHECKLIST")
        print("#" * 70)

        # 1. Carregar inteligencia
        self.load_intelligence()

        # 2. Carregar dados do cliente
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not dossier or not tenant:
            print("[ERRO] Tenant ou BrandDossier nao encontrado.")
            return

        # 3. Cruzar catalogo com cliente
        print("\n  [CRUZAMENTO] Buscando copys de referencia para o perfil do cliente...")
        references = self.find_best_references(
            niche_keywords=["marketing", "digital", "servico", "tecnologia", "site", "web"],
            product_type_keywords=["servico", "saas", "software", "consultoria"]
        )
        print(f"  [OK] {len(references)} copys de referencia selecionadas.")
        for i, ref in enumerate(references):
            print(f"       {i+1}. [{ref.get('framework')}] {ref.get('title', 'N/A')[:60]} — {ref.get('niche')}")

        # Montar contexto das referencias
        ref_text = ""
        for i, ref in enumerate(references):
            ref_text += f"\n--- REFERENCIA {i+1} ---\n"
            ref_text += f"Titulo: {ref.get('title', 'N/A')}\n"
            ref_text += f"Framework: {ref.get('framework', 'N/A')}\n"
            ref_text += f"Big Idea: {ref.get('big_idea', 'N/A')}\n"
            ref_text += f"Mecanismo Unico: {ref.get('unique_mechanism', 'N/A')}\n"
            ref_text += f"Hook: {ref.get('hook_type', 'N/A')}\n"
            ref_text += f"Emocao: {ref.get('primary_emotion', 'N/A')}\n"
            ref_text += f"Gatilhos: {ref.get('psychological_triggers', [])}\n"
            ref_text += f"Elementos de Conversao: {ref.get('conversion_elements', [])}\n"
            ref_text += f"Licoes: {ref.get('key_lessons', [])}\n"

        # Contexto do cliente
        ctx = f"""
PRODUTO: "Bio que Vende" — Servico Done-For-You (DFY) de Construcao de Link Pages de altissima conversao.
PRECO: R$ 50,00 — Pagamento unico. Sem hospedagem, sem dominio, sem mensalidade.
PROPOSTA: Nos fazemos TUDO pelo cliente. Ele nao precisa aprender nada. Entregamos pronto.
TRANSFORMACAO CRISTALINA: O cliente sai de uma presenca digital invisivel e amadora (perdendo vendas e autoridade) para o estado de "Autoridade Imediata" com uma Bio que Vende. Ganho brutal em confianca, taxas de conversao e destaque absoluto da concorrencia.
NOS NAO VENDEMOS CURSOS, MENTORIAS OU GUIAS. Vendemos a EXECUCAO.

PERSONA: {json.dumps(dossier.persona_profile, ensure_ascii=False)[:2000]}
MARCA: {json.dumps(dossier.cult_branding, ensure_ascii=False)[:2000]}
OCEANO AZUL: {json.dumps(dossier.errc_matrix, ensure_ascii=False)[:1500]}
"""

        sys_master = """Voce e o Copy Chief mais bem pago do Brasil. Voce escreve copys que faturam 8 digitos.
REGRAS ABSOLUTAS:
1. Voce NAO vende cursos, mentorias, guias ou tutoriais. Voce vende um SERVICO onde NOS fazemos o trabalho.
2. O produto se chama "Bio que Vende" (servico de Link Pages por R$ 50).
3. A TRANSFORMACAO DO CLIENTE (Antes vs Depois) e os beneficios/vantagens irrefutaveis contra a concorrencia DEVEM ser o foco central absoluto da copy.
4. COMO NAO TEMOS DEPOIMENTOS AINDA, E ESTRITAMENTE PROIBIDO inventar depoimentos falsos. Em vez disso, APLIQUE PROVA CIENTIFICA E EMPIRICA (dados, neurociencia, logica, regras de UI/UX, vieses cognitivos de confianca) para provar por que a Bio que Vende funciona.
5. Use as REFERENCIAS DO SWIPE FILE como modelo estrutural. Adapte a cadencia e agressividade delas para o nosso servico.
6. Seja EXTENSO, PROFUNDO e COMPLETO. Nada generico.
7. Escreva em portugues brasileiro, com tom direto e profissional mas acessivel."""

        # 4. GERAR VSL
        print("\n  [GERANDO] VSL Completa...")
        prompt_vsl = f"""Escreva o roteiro COMPLETO de uma Video Sales Letter (VSL) de alta conversao para o nosso servico.

ESTRUTURA OBRIGATORIA (baseada nas copys de referencia):
- THE LEAD (Pattern Interrupt + Gancho nos primeiros 5 segundos)
- THE STATUS QUO SHATTER (Quebre a crenca falsa do mercado)
- THE ORIGIN STORY (Historia de origem da marca)
- THE MECHANISM & TRANSFORMATION (Apresente o Mecanismo Unico e pinte claramente o estado pos-compra/transformacao do cliente)
- THE EMPIRICAL PROOF (PROIBIDO DEPOIMENTOS. Use Prova Cientifica, fatos de UX/UI, logica de mercado e gatilhos de conversao como prova de autoridade)
- THE OFFER STACK (Empacote a oferta de forma irrecusavel)
- THE CLOSE (Urgencia + CTA final)

Inclua indicacoes de B-ROLL entre colchetes.
Tempo estimado: 12-15 minutos de video.

CONTEXTO DO CLIENTE:
{ctx}

COPYS DE REFERENCIA DO SWIPE FILE (USE A ESTRUTURA DELAS):
{ref_text}
"""
        vsl = self._call_openai(sys_master, prompt_vsl, temperature=0.6)
        print(f"  [OK] VSL gerada: {len(vsl)} caracteres.")

        # 5. GERAR LSL
        print("\n  [GERANDO] Long Sales Letter...")
        prompt_lsl = f"""Escreva uma Carta de Vendas Longa (Long Form Sales Letter) COMPLETA para uma pagina de vendas web.

ESTRUTURA OBRIGATORIA:
- HEADLINE MATADORA (usando os 4 U's: Urgente, Util, Unico, Ultra-especifico)
- SUB-HEADLINE que amplifica a curiosidade
- LEAD com historia ou dado chocante
- CORPO com Storytelling (transicao profunda da dor para a solucao e a transformacao clara de vida/carreira)
- SECAO DO MECANISMO UNICO (por que a "Bio que Vende" funciona e destrói a concorrência)
- PROVA CIENTIFICA E EMPIRICA (Sem depoimentos fakes. Prove atraves de neurociencia, design focado em conversao, logica e estatisticas de UX)
- A OFERTA IRRECUSAVEL (Godfather Offer) com stack de valor
- GARANTIA / REVERSAO DE RISCO
- URGENCIA e ESCASSEZ
- CTA FINAL agressivo
- P.S. (sempre incluir pelo menos 2 P.S.)

A carta deve ter no minimo 2000 palavras. Seja detalhista, profundo e persuasivo.

CONTEXTO DO CLIENTE:
{ctx}

COPYS DE REFERENCIA DO SWIPE FILE:
{ref_text}
"""
        lsl = self._call_openai(sys_master, prompt_lsl, temperature=0.6)
        print(f"  [OK] LSL gerada: {len(lsl)} caracteres.")

        # 6. GERAR ANUNCIOS
        print("\n  [GERANDO] 3 Anuncios Meta Ads...")
        prompt_ads = f"""Escreva 3 anuncios COMPLETOS para Meta Ads (Facebook/Instagram).

Cada anuncio deve ter:
- HOOK forte (primeiros 3 segundos / primeira frase)
- CORPO longo no estilo storytelling/advertorial (minimo 200 palavras cada)
- CTA claro e urgente
- Sugestao de criativo visual

ANGULOS OBRIGATORIOS:
- Anuncio 1: Angulo MEDO (O alto custo financeiro e de imagem de uma presenca amadora)
- Anuncio 2: Angulo TRANSFORMACAO (O antes vs depois de se posicionar como autoridade inquestionavel por apenas R$ 50)
- Anuncio 3: Angulo PROVA CIENTIFICA (Destrua as objecoes com dados irrefutaveis sobre a primeira impressao visual e tempo de atencao online)

CONTEXTO DO CLIENTE:
{ctx}

COPYS DE REFERENCIA:
{ref_text}
"""
        ads = self._call_openai(sys_master, prompt_ads, temperature=0.6)
        print(f"  [OK] Anuncios gerados: {len(ads)} caracteres.")

        # 7. VALIDAR COM CHECKLIST
        print("\n  [VALIDANDO] Passando pecas pelo Checklist 8 Digitos (50 itens)...")
        checklist_items = []
        for cat in self.checklist.get("categories", []):
            for item in cat.get("items", []):
                checklist_items.append(f"[{item['id']}] ({item['weight']}) {item['question']}")
        checklist_text = "\n".join(checklist_items)

        prompt_val = f"""Voce e o Auditor de Copy mais rigoroso do mercado. Avalie as 3 pecas abaixo
usando CADA UM dos 50 itens do checklist. Para cada item, responda SIM ou NAO.
Ao final, de a nota total (X/50) para cada peca e um parecer brutal.

CHECKLIST (50 ITENS):
{checklist_text}

=== PECA 1: VSL ===
{vsl[:3500]}

=== PECA 2: LONG SALES LETTER ===
{lsl[:3500]}

=== PECA 3: ANUNCIOS META ADS ===
{ads[:3500]}

Formato de resposta:
Para cada peca, liste: Nota X/50, itens que FALHARAM (numero e motivo), e parecer final.
Minimo para aprovacao: 45/50.
"""
        validacao = self._call_openai(
            "Voce e um auditor implacavel. Seja brutal, honesto e detalhista. Sem piedade.",
            prompt_val,
            temperature=0.2
        )
        print(f"  [OK] Validacao concluida: {len(validacao)} caracteres.")

        # 8. COMPILAR PDF
        print("\n  [PDF] Compilando documento final...")
        pdf = CampaignPDF()
        pdf.alias_nb_pages()

        # Capa
        pdf.add_page()
        pdf.section_title("1. Copys de Referencia Selecionadas do Swipe File")
        for i, ref in enumerate(references):
            pdf.section_subtitle(f"{i+1}. {ref.get('title', 'N/A')}")
            info = f"Nicho: {ref.get('niche')} | Framework: {ref.get('framework')} | Emocao: {ref.get('primary_emotion')}\n"
            info += f"Big Idea: {ref.get('big_idea', 'N/A')}\n"
            info += f"Mecanismo Unico: {ref.get('unique_mechanism', 'N/A')}\n"
            info += f"Licoes: {', '.join(ref.get('key_lessons', []))}"
            pdf.body_text(info)

        # VSL
        pdf.add_page()
        pdf.section_title("2. Video Sales Letter (VSL) — Roteiro Completo")
        pdf.body_text(vsl)

        # LSL
        pdf.add_page()
        pdf.section_title("3. Long Sales Letter (Carta de Vendas) — Texto Completo")
        pdf.body_text(lsl)

        # Anuncios
        pdf.add_page()
        pdf.section_title("4. Anuncios Meta Ads (3 Pecas)")
        pdf.body_text(ads)

        # Validacao
        pdf.add_page()
        pdf.section_title("5. Auditoria do Checklist 8 Digitos (50 Itens)")
        pdf.highlight_box(f"Minimo para aprovacao: 45/50")
        pdf.body_text(validacao)

        # Checklist completo
        pdf.add_page()
        pdf.section_title("6. Checklist Completo (Referencia)")
        for cat in self.checklist.get("categories", []):
            pdf.section_subtitle(cat.get("category_name", ""))
            for item in cat.get("items", []):
                line = f"[{item['id']}] ({item['weight']}) {item['question']}"
                pdf.body_text(line)

        # Salvar
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        pdf_path = os.path.join(OUTPUT_DIR, "campanha_final_copy.pdf")
        pdf.output(pdf_path)
        print(f"\n  [FINALIZADO] PDF salvo em: {pdf_path}")

        self.db.close()
        return pdf_path


if __name__ == "__main__":
    load_dotenv()
    init_db()
    worker = CopyChiefPDFWorker()
    worker.generate_campaign(21)
