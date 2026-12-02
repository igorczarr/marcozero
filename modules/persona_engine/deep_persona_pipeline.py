# modules/persona_engine/deep_persona_pipeline.py
"""
Pipeline V3 de Síntese de Persona em 3 Estágios + Motor de PDF VRTICE.
Orquestra o fluxo completo: 
JSON Massivo V3 → Batch Analyzer → Archetype Synthesizer → Strategic Narrator → Persona PDF Engine.

Novidades V3:
- Dados multi-idioma (BR, EN, ES) agrupados por vídeo
- Google Business reviews reais (elogios + críticas)
- Audience Intelligence (interesses, rotina, referências)
- Prompts de IA reformulados (publicitário sênior)
"""
import os
import sys
import json
import time
from datetime import datetime

# Encoding fix para Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, '.env'))

from modules.persona_engine.analyzer import BatchCommentAnalyzer
from modules.persona_engine.synthesizer import ArchetypeSynthesizer
from modules.persona_engine.strategic_narrator import StrategicNarrator
from modules.exports.persona_pdf_engine import PersonaPDFEngine
from modules.taxonomy import get_taxonomy_prompt


class DeepPersonaPipeline:
    """
    Orquestrador do Pipeline V3 de 3 Estágios para Síntese de Persona + Geração de PDFs.
    """

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.analyzer = BatchCommentAnalyzer(api_key=api_key)
        self.synthesizer = ArchetypeSynthesizer(api_key=api_key)
        self.narrator = StrategicNarrator(api_key=api_key)
        self.pdf_engine = PersonaPDFEngine()
        self.output_dir = os.path.join(BASE_DIR, "output")
        os.makedirs(self.output_dir, exist_ok=True)

    def _load_and_flatten_comments(self, raw_data: dict) -> tuple:
        """
        Carrega e normaliza comentários de todas as plataformas e idiomas.
        Retorna (all_comments, platform_counts, youtube_intelligence, audience_intelligence, google_reviews)
        """
        all_comments = []
        platform_counts = {}
        
        # YouTube BR
        yt_br = raw_data.get("youtube_br", {})
        br_comments = yt_br.get("all_comments", yt_br.get("comments", []))
        if br_comments:
            platform_counts["YOUTUBE_BR"] = len(br_comments)
            for c in br_comments:
                all_comments.append({
                    "text": c.get("text", ""),
                    "text_clean": c.get("text", ""),
                    "platform": "YOUTUBE_BR",
                    "likes": int(c.get("like_count", 0)),
                    "parent_topic": c.get("source_video_title", ""),
                    "source_title": c.get("source_video_title", ""),
                    "source_video_tags": c.get("source_video_tags", []),
                    "source_video_views": c.get("source_video_views", 0),
                })
        
        # YouTube EN
        yt_en = raw_data.get("youtube_en", {})
        en_comments = yt_en.get("all_comments", yt_en.get("comments", []))
        if en_comments:
            platform_counts["YOUTUBE_EN"] = len(en_comments)
            for c in en_comments:
                all_comments.append({
                    "text": c.get("text", ""),
                    "text_clean": c.get("text", ""),
                    "platform": "YOUTUBE_EN",
                    "likes": int(c.get("like_count", 0)),
                    "parent_topic": c.get("source_video_title", ""),
                    "source_title": c.get("source_video_title", ""),
                    "source_video_tags": c.get("source_video_tags", []),
                    "source_video_views": c.get("source_video_views", 0),
                })
        
        # YouTube ES
        yt_es = raw_data.get("youtube_es", {})
        es_comments = yt_es.get("all_comments", yt_es.get("comments", []))
        if es_comments:
            platform_counts["YOUTUBE_ES"] = len(es_comments)
            for c in es_comments:
                all_comments.append({
                    "text": c.get("text", ""),
                    "text_clean": c.get("text", ""),
                    "platform": "YOUTUBE_ES",
                    "likes": int(c.get("like_count", 0)),
                    "parent_topic": c.get("source_video_title", ""),
                    "source_title": c.get("source_video_title", ""),
                    "source_video_tags": c.get("source_video_tags", []),
                    "source_video_views": c.get("source_video_views", 0),
                })
        
        # Amazon Reviews (VoC de compradores reais do nicho)
        amazon_list = raw_data.get("amazon_reviews", [])
        if amazon_list:
            platform_counts["AMAZON_REVIEWS"] = len(amazon_list)
            for c in amazon_list:
                txt = c.get("text") or c.get("body") or c.get("review") or ""
                if not txt:
                    continue
                all_comments.append({
                    "text": txt,
                    "text_clean": txt,
                    "platform": "AMAZON_REVIEWS",
                    "likes": int(c.get("helpful_votes", c.get("likes", 0)) or 0),
                    "parent_topic": c.get("product_title", c.get("keyword", "")),
                    "source_title": c.get("product_title", c.get("title", "Amazon Review")),
                    "stars": c.get("rating", c.get("stars", 0)),
                })

        # Reddit (debates e perguntas orgânicas)
        reddit_list = raw_data.get("reddit_comments", [])
        if reddit_list:
            platform_counts["REDDIT"] = len(reddit_list)
            for c in reddit_list:
                txt = c.get("text") or c.get("text_clean") or c.get("body") or ""
                if not txt:
                    continue
                all_comments.append({
                    "text": txt,
                    "text_clean": c.get("text_clean", txt),
                    "platform": "REDDIT",
                    "likes": int(c.get("likes", c.get("score", 0)) or 0),
                    "parent_topic": c.get("parent_topic", c.get("subreddit", "")),
                    "source_title": c.get("source_title", "Reddit"),
                })

        # X / Twitter (opiniões e dores em tempo real)
        x_list = raw_data.get("x_comments", [])
        if x_list:
            platform_counts["X"] = len(x_list)
            for c in x_list:
                txt = c.get("text") or c.get("text_clean") or c.get("full_text") or ""
                if not txt:
                    continue
                all_comments.append({
                    "text": txt,
                    "text_clean": c.get("text_clean", txt),
                    "platform": "X",
                    "likes": int(c.get("likes", c.get("favorite_count", 0)) or 0),
                    "parent_topic": c.get("parent_topic", ""),
                    "source_title": c.get("source_title", "X"),
                })

        # Reclame Aqui (legado)
        ra_list = raw_data.get("reclame_aqui_complaints", [])
        if ra_list:
            platform_counts["RECLAME_AQUI"] = len(ra_list)
            for c in ra_list:
                all_comments.append({
                    "text": c.get("text", c.get("body", "")),
                    "text_clean": c.get("text", c.get("body", "")),
                    "platform": "RECLAME_AQUI",
                    "likes": int(c.get("votes", c.get("likes", 0))),
                    "parent_topic": c.get("source", ""),
                    "source_title": c.get("source", ""),
                })
        
        # Google Business Reviews (V3 - reviews reais)
        gmb_data = raw_data.get("google_business_reviews", {})
        gmb_flat = gmb_data.get("all_reviews_flat", [])
        if gmb_flat:
            platform_counts["GOOGLE_BUSINESS"] = len(gmb_flat)
            for c in gmb_flat:
                all_comments.append({
                    "text": c.get("text", ""),
                    "text_clean": c.get("text", ""),
                    "platform": "GOOGLE_BUSINESS",
                    "likes": 0,
                    "parent_topic": c.get("source", ""),
                    "source_title": c.get("source", ""),
                    "stars": c.get("stars", 0),
                    "sentiment": c.get("sentiment", "neutral"),
                })
        
        # Fallback para formato legado (youtube_comments direto)
        yt_legacy = raw_data.get("youtube_comments", [])
        if yt_legacy and not br_comments:
            platform_counts["YOUTUBE"] = len(yt_legacy)
            for c in yt_legacy:
                all_comments.append({
                    "text": c.get("text", c.get("body", "")),
                    "text_clean": c.get("text_clean", c.get("text", c.get("body", ""))),
                    "platform": "YOUTUBE",
                    "likes": int(c.get("votes", c.get("likes", 0))),
                    "parent_topic": c.get("source", c.get("parent_topic", "")),
                    "source_title": c.get("source", c.get("source_title", "")),
                })
        
        # Extrair inteligência complementar
        youtube_intelligence = {
            "br": {
                "top_tags": yt_br.get("top_tags", []),
                "top_headlines": yt_br.get("top_headlines", []),
                "total_videos_analyzed": len(yt_br.get("most_viewed", [])) + len(yt_br.get("most_relevant", []))
            },
            "en": {
                "top_tags": yt_en.get("top_tags", []),
                "top_headlines": yt_en.get("top_headlines", []),
                "total_videos_analyzed": len(yt_en.get("most_viewed", [])) + len(yt_en.get("most_relevant", []))
            },
            "es": {
                "top_tags": yt_es.get("top_tags", []),
                "top_headlines": yt_es.get("top_headlines", []),
                "total_videos_analyzed": len(yt_es.get("most_viewed", [])) + len(yt_es.get("most_relevant", []))
            }
        }
        
        audience_intelligence = raw_data.get("audience_intelligence", {})
        
        return all_comments, platform_counts, youtube_intelligence, audience_intelligence, gmb_data

    def run(self, json_path: str, niche_name: str, strategic_briefing: dict, batch_size: int = 40):
        """
        Executa o pipeline V3 completo de 3 estágios + suíte de PDFs.
        """
        print("=" * 80)
        print("🧠 DEEP PERSONA PIPELINE V3 — MOTOR DE SÍNTESE E PDFS VRTICE")
        print("=" * 80)
        print(f"📦 JSON Massivo: {json_path}")
        print(f"🎯 Nicho: {niche_name}")
        print(f"⏰ Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

        # -------------------------------------------------------------------
        # CARREGAR DADOS BRUTOS V3
        # -------------------------------------------------------------------
        print("\n[Pipeline] 📂 Carregando dados brutos do disco...")
        with open(json_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)

        all_comments, platform_counts, youtube_intelligence, audience_intelligence, gmb_data = \
            self._load_and_flatten_comments(raw_data)
        
        # LIMIT TO 2000 COMMENTS TO AVOID MASSIVE API COSTS AND HOURS OF RUNTIME
        if len(all_comments) > 2000:
            print(f"[Pipeline] ⚠️ Reduzindo amostragem de {len(all_comments)} para 2.000 comentários mais relevantes...")
            all_comments = all_comments[:2000]

        total_comments = len(all_comments)
        counts_str = " + ".join([f"{count} {plat}" for plat, count in platform_counts.items()])
        print(f"[Pipeline] ✅ {total_comments} comentários prontos para IA ({counts_str})")

        # -------------------------------------------------------------------
        # ESTÁGIO 1: BATCH ANALYZER V3 (GPT-4o-mini)
        # -------------------------------------------------------------------
        print("\n" + "=" * 80)
        print("🔬 ESTÁGIO 1: BATCH COMMENT ANALYZER V3 (GPT-4o-mini)")
        print("=" * 80)

        niche_context = (
            f"Nicho: {strategic_briefing.get('niche', niche_name)} | "
            f"Público: {strategic_briefing.get('audience', '')} | "
            f"Especialista/Dono: {strategic_briefing.get('owner_name', '')} (@{strategic_briefing.get('owner_instagram', '')}) | "
            f"Modelo de Negócio: {strategic_briefing.get('business_type', '')} - {strategic_briefing.get('business_description', '')} | "
            f"Ticket/Preço: {strategic_briefing.get('price_range', '')} | "
            f"Mecanismo Único/Diferencial: {strategic_briefing.get('unique_mechanism', '')} | "
            f"Objetivos: {strategic_briefing.get('goals_short_term', '')} (curto), {strategic_briefing.get('goals_long_term', '')} (longo) | "
            f"Objeção Principal: {strategic_briefing.get('main_objection_from_clients', '')}"
        )
        
        aggregated_insights = {
            "pain_points": [],
            "desires": [],
            "objections": [],
            "false_beliefs": [],
            "vocabulary_terms": set(),
            "specific_references": set(),
            "golden_quotes": [],
            "total_prompt_tokens": 0,
            "total_completion_tokens": 0,
        }

        total_batches = (total_comments + batch_size - 1) // batch_size
        
        for batch_idx in range(total_batches):
            start_i = batch_idx * batch_size
            end_i = min(start_i + batch_size, total_comments)
            current_batch = all_comments[start_i:end_i]

            print(f"\n  [{batch_idx + 1}/{total_batches}] Analisando comentários {start_i + 1} a {end_i}...")
            insights = self.analyzer.analyze_batch(current_batch, niche_context=niche_context)

            aggregated_insights["pain_points"].extend(insights.get("pain_points", []))
            aggregated_insights["desires"].extend(insights.get("desires", []))
            aggregated_insights["objections"].extend(insights.get("objections", []))
            aggregated_insights["false_beliefs"].extend(insights.get("false_beliefs", []))
            aggregated_insights["golden_quotes"].extend(insights.get("golden_quotes", []))
            
            for term in insights.get("vocabulary_terms", []):
                if term and len(term) > 2:
                    aggregated_insights["vocabulary_terms"].add(term)
                    
            for ref in insights.get("specific_references", []):
                if ref and len(ref) > 2:
                    aggregated_insights["specific_references"].add(ref)

            usage = insights.get("_usage", {})
            aggregated_insights["total_prompt_tokens"] += usage.get("prompt_tokens", 0)
            aggregated_insights["total_completion_tokens"] += usage.get("completion_tokens", 0)

            time.sleep(0.2)

        aggregated_insights["vocabulary_terms"] = sorted(list(aggregated_insights["vocabulary_terms"]))
        aggregated_insights["specific_references"] = sorted(list(aggregated_insights["specific_references"]))
        safe_name = niche_name.lower().replace(" ", "_")
        insights_path = os.path.join(self.output_dir, f"insights_consolidado_{safe_name}.json")
        
        with open(insights_path, 'w', encoding='utf-8') as f:
            json.dump(aggregated_insights, f, ensure_ascii=False, indent=2)

        print(f"\n[Estágio 1] ✅ ANÁLISE DE LOTES CONCLUÍDA!")
        print(f"   -> Dores: {len(aggregated_insights['pain_points'])} | Desejos: {len(aggregated_insights['desires'])} | Objeções: {len(aggregated_insights['objections'])}")
        print(f"   -> Golden Quotes: {len(aggregated_insights['golden_quotes'])} | Vocabulário: {len(aggregated_insights['vocabulary_terms'])}")
        print(f"   -> Salvo em: {insights_path}")

        # -------------------------------------------------------------------
        # TRUNCAR INSIGHTS PARA EVITAR ERRO DE RATE LIMIT (30K TPM) NO GPT-4O
        # -------------------------------------------------------------------
        ai_insights = {
            "pain_points": aggregated_insights["pain_points"][:60],
            "desires": aggregated_insights["desires"][:60],
            "objections": aggregated_insights["objections"][:60],
            "false_beliefs": aggregated_insights["false_beliefs"][:60],
            "vocabulary_terms": aggregated_insights["vocabulary_terms"][:60],
            "specific_references": aggregated_insights["specific_references"][:60],
            "golden_quotes": aggregated_insights["golden_quotes"][:60]
        }

        # -------------------------------------------------------------------
        # ESTÁGIO 2: ARCHETYPE SYNTHESIZER V3 (GPT-4o)
        # -------------------------------------------------------------------
        print("\n" + "=" * 80)
        print("🧠 ESTÁGIO 2: ARCHETYPE SYNTHESIZER V3 (GPT-4o)")
        print("=" * 80)

        synthesis_result = self.synthesizer.synthesize(
            aggregated_insights=ai_insights,
            niche_context=niche_context,
            audience_description=strategic_briefing.get('audience', ''),
        )

        archetypes_path = os.path.join(self.output_dir, f"archetypes_{safe_name}.json")
        with open(archetypes_path, 'w', encoding='utf-8') as f:
            json.dump(synthesis_result, f, ensure_ascii=False, indent=2)

        archetypes = synthesis_result.get("archetypes", [])
        print(f"\n[Estágio 2] ✅ SÍNTESE CONCLUÍDA! {len(archetypes)} Arquétipos gerados.")

        # -------------------------------------------------------------------
        # ESTÁGIO 3: STRATEGIC NARRATOR V3 (GPT-4o)
        # -------------------------------------------------------------------
        print("\n" + "=" * 80)
        print("📜 ESTÁGIO 3: STRATEGIC NARRATOR V3 (GPT-4o)")
        print("=" * 80)

        raw_stats = {
            "total_comments": total_comments,
            "total_pains": len(aggregated_insights["pain_points"]),
            "total_desires": len(aggregated_insights["desires"]),
            "total_objections": len(aggregated_insights["objections"]),
            "total_beliefs": len(aggregated_insights["false_beliefs"]),
            "total_quotes": len(aggregated_insights["golden_quotes"]),
            "total_vocab": len(aggregated_insights["vocabulary_terms"]),
            "platforms_breakdown": platform_counts,
        }

        # Enriquecer o strategic_briefing com dados V3
        enriched_briefing = {**strategic_briefing}
        enriched_briefing["youtube_intelligence"] = youtube_intelligence
        enriched_briefing["audience_intelligence"] = audience_intelligence
        enriched_briefing["google_reviews"] = gmb_data.get("sentiment_summary", {})

        taxonomy_prompt = get_taxonomy_prompt()
        dossier_md = self.narrator.generate_dossier(
            archetypes_data=synthesis_result,
            strategic_briefing=enriched_briefing,
            taxonomy_prompt=taxonomy_prompt,
            raw_stats=raw_stats,
            raw_insights=ai_insights,
        )

        estudo_path = os.path.join(self.output_dir, f"ESTUDO_FINAL_persona_{safe_name}.md")
        with open(estudo_path, 'w', encoding='utf-8') as f:
            f.write(dossier_md)

        word_count = len(dossier_md.split())
        print(f"\n[Estágio 3] ✅ ESTUDO EXECUTIVO FINAL GERADO!")
        print(f"   -> {word_count} palavras | {len(dossier_md)} caracteres")
        print(f"   -> Salvo em: {estudo_path}")

        # -------------------------------------------------------------------
        # ESTÁGIO 4: GERADOR DE PDFS VRTICE
        # -------------------------------------------------------------------
        print("\n" + "=" * 80)
        print("📄 ESTÁGIO 4: GERADOR DE PDFS DE APRESENTAÇÃO VRTICE")
        print("=" * 80)

        pdf_results = self.pdf_engine.generate_all_suite(niche_name, owner_name=strategic_briefing.get("owner_name", ""))

        # -------------------------------------------------------------------
        # SUMÁRIO FINAL
        # -------------------------------------------------------------------
        print("\n" + "=" * 80)
        print("🏆 PIPELINE V3 DE PERSONA E SUÍTE DE PDFS CONCLUÍDOS COM SUCESSO!")
        print("=" * 80)
        print(f"📊 Comentários processados: {total_comments} ({counts_str})")
        print(f"📜 Dossiê Markdown: {estudo_path} ({word_count} palavras)")
        print(f"📄 PDF Executivo: {pdf_results['pdf_dossier']}")
        print(f"📄 PDF Arquétipos: {pdf_results['pdf_archetypes']}")
        print(f"📄 PDF Evidências: {pdf_results['pdf_evidence']}")
        print(f"⏰ Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

        return {
            "insights_path": insights_path,
            "archetypes_path": archetypes_path,
            "dossier_path": estudo_path,
            "pdf_results": pdf_results,
            "stats": raw_stats,
        }


if __name__ == "__main__":
    JSON_PATH = os.path.join(BASE_DIR, "output", "MASSIVE_dossie_bruto_design_socialmedia_b2b.json")
    
    STRATEGIC_BRIEFING = {
        "niche": "Design e Social Media para Prestadores de Serviço (B2B)",
        "audience": "Empreendedores adultos que vendem serviços (não produtos). Médicos, advogados, consultores, arquitetos.",
        "product": "Identidade Visual e Gerenciamento de Instagram",
        "competitors": "Ana Couto (Branding Corporativo), Marcelo Kimura (ID Visual Premium), Gabriel Eich (Design de Conversão/Carrosséis)",
        "common_enemy": "A ilusão de que 'postar todo dia' ou usar 'templates do Canva' atrai clientes qualificados.",
        "unique_mechanism": "Branding Estratégico de Percepção de Valor.",
    }

    pipeline = DeepPersonaPipeline()
    pipeline.run(
        json_path=JSON_PATH,
        niche_name="Design_SocialMedia_B2B",
        strategic_briefing=STRATEGIC_BRIEFING,
        batch_size=40,
    )
