"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Check,
  Compass,
  Copy,
  Download,
  Eye,
  FileText,
  Lock,
  Mail,
  MessageCircle,
  MessageSquareWarning,
  Phone,
  Radar,
  Share2,
  ShieldCheck,
  Target,
  User,
  Zap,
} from "lucide-react";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";

export interface XRayDiagnosticData {
  business_name: string;
  segment: string;
  city_or_scope: string;
  resolved_subniche?: string;
  resolved_macro?: string;
  data_quality?: string;
  editor_mode?: string;
  lead_name?: string;
  source_telemetry?: {
    elapsed_s?: number;
    memory?: { warm_signals?: number; new_signals_from_praca?: number; total_used?: number };
    sources?: Array<{ source: string; status: string; items: number; cache_hit?: boolean }>;
    page_reading?: Record<string, Record<string, number>>;
    sources_ok?: string[];
  };
  persona_snapshot?: {
    voice_quotes?: Array<{ code: string; quote: string; platform: string; url?: string }>;
    lexicon_top?: string[];
    dominant_emotions?: string[];
  };
  market_snapshot?: {
    local_competitors?: Array<{
      name: string;
      rating?: number | null;
      reviews?: number;
      category?: string;
      website?: string;
      observed_promise?: string;
    }>;
    absa_critical?: Array<{ aspect: string; negative_rate: number; mentions: number }>;
    primary_white_space?: { code: string; title: string; blue_ocean_angle: string };
  };
  studio_sample?: {
    available: boolean;
    format?: string;
    letter?: { title?: string; author?: string; category?: string; framework?: string; big_idea?: string };
    blocks?: Array<{
      tag: string;
      role: string;
      content: string;
      evidence_code?: string;
      markers?: Array<{ label: string; pillar: string; suggestion: string }>;
    }>;
    caption?: { hook_line?: string; body?: string; cta_line?: string; template?: string };
    art_direction?: { summary?: string; checklist?: string[] };
    human_slots_note?: string;
  };
  evidence_index?: Array<{ code: string; platform: string; url?: string; excerpt: string }>;
  sector_intelligence?: {
    canonical_subniche: string;
    macro_sector: string;
    sophistication_stage: number;
    sophistication_label: string;
    regulatory_body: string;
    typical_price_bands: string[];
    porter_diagnosis: string;
  };
  positioning_opportunity: {
    title: string;
    summary: string;
    saturated_promises_to_avoid: string[];
  };
  errc_action_plan?: {
    eliminar?: string;
    reduzir?: string;
    elevar?: string;
    criar?: string;
  };
  top_audience_pains: Array<{
    rank: string;
    evidence_code?: string;
    source_platform?: string;
    pain: string;
    buyer_inner_monologue?: string;
    commercial_impact: string;
    antidote?: string;
  }>;
  competitor_blindspot: {
    title: string;
    summary: string;
    strategic_warning: string;
  };
  weekly_commercial_angle: {
    title: string;
    hook: string;
    structure: string[];
  };
  ready_to_record_script?: {
    swipe_reference: string;
    why_this_structure_works: string;
    blocks: Array<{
      stage: string;
      role?: string;
      spoken_copy: string;
      evidence_code?: string;
    }>;
  };
  whatsapp_closing_playbook?: {
    cta_keyword: string;
    opening_reply: string;
    qualifying_question: string;
    risk_reversal_offer: string;
  };
  quick_win_72h?: string[];
  sample_transparency: {
    note: string;
  };
}

interface MacroSegmentGroup {
  macro_slug: string;
  macro_label: string;
  subniches: Array<{ slug: string; label: string; full_name?: string }>;
}

export interface XRayApiResponse {
  share_token: string;
  share_path: string;
  pdf_download_path?: string;
  lead_saved?: boolean;
  email_delivery?: {
    sent: boolean;
    mode: string;
  };
  diagnostic: XRayDiagnosticData;
}

const QUICK_SEGMENTS = [
  "Odontologia Estética",
  "Medicina Integrativa",
  "Advocacia Empresarial",
  "Contabilidade Consultiva",
  "Arquitetura Alto Padrão",
  "Nutrição Clínica",
  "Agência de Tráfego Pago",
  "Psicologia Clínica",
];

interface InlineMarketXRayProps {
  refCode?: string;
  compactHeader?: boolean;
}

export function InlineMarketXRay({
  refCode = "",
  compactHeader = false,
}: InlineMarketXRayProps) {
  const [segment, setSegment] = useState("");
  const [macroSlug, setMacroSlug] = useState("");
  const [subnicheSlug, setSubnicheSlug] = useState("");
  const [macroCatalog, setMacroCatalog] = useState<MacroSegmentGroup[]>([]);
  const [businessName, setBusinessName] = useState("");
  const [cityOrScope, setCityOrScope] = useState("São Paulo");
  const [handleOrUrl, setHandleOrUrl] = useState("");
  const [leadName, setLeadName] = useState("");
  const [contactEmail, setContactEmail] = useState("");
  const [contactWhatsapp, setContactWhatsapp] = useState("");

  const [loading, setLoading] = useState(false);
  const [progressStage, setProgressStage] = useState("");
  const [progressPct, setProgressPct] = useState(0);
  const [error, setError] = useState("");
  const [result, setResult] = useState<XRayApiResponse | null>(null);
  const [copiedLink, setCopiedLink] = useState(false);
  const [copiedScript, setCopiedScript] = useState(false);
  const [copiedWhatsapp, setCopiedWhatsapp] = useState(false);
  const [suggestedSegments, setSuggestedSegments] = useState<string[]>(QUICK_SEGMENTS);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    fetch(`${API_URL}/api/public/market-xray/segments`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data || !Array.isArray(data.segments)) return;
        setMacroCatalog(data.segments);
        const labels: string[] = [];
        for (const macro of data.segments) {
          if (Array.isArray(macro?.subniches) && macro.subniches[0]?.label) {
            const raw = String(macro.subniches[0].label);
            const clean = raw.split(",")[0].split("&")[0].trim();
            if (clean && !labels.includes(clean)) labels.push(clean);
          }
          if (labels.length >= 8) break;
        }
        if (labels.length >= 4) {
          setSuggestedSegments(labels);
        }
      })
      .catch(() => {});
  }, [API_URL]);

  const selectedMacroObj = macroCatalog.find((m) => m.macro_slug === macroSlug) || null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (segment.trim().length < 2 || businessName.trim().length < 2) {
      setError("Informe seu segmento e o nome do seu negócio.");
      return;
    }
    if (leadName.trim().length < 2) {
      setError("Informe seu nome para emitirmos o Estudo Raio-X nominal.");
      return;
    }
    if (!contactEmail.includes("@") || !contactEmail.includes(".")) {
      setError("Informe um e-mail válido para receber o Estudo diagramado em PDF.");
      return;
    }
    const digitsOnly = contactWhatsapp.replace(/\D/g, "");
    if (digitsOnly.length < 10) {
      setError("Informe seu WhatsApp com DDD (ex.: 11 99999-9999).");
      return;
    }

    setLoading(true);
    setProgressPct(6);
    setProgressStage("Carregando a memória viva do subnicho…");
    const reqBody = {
      segment: segment.trim(),
      business_name: businessName.trim(),
      city_or_scope: cityOrScope.trim() || "Brasil",
      handle_or_url: handleOrUrl.trim(),
      macro_slug: macroSlug && macroSlug !== "outro" ? macroSlug : null,
      subniche_slug: subnicheSlug && subnicheSlug !== "outro" ? subnicheSlug : null,
      lead_name: leadName.trim(),
      contact_email: contactEmail.trim().toLowerCase(),
      contact_whatsapp: contactWhatsapp.trim(),
      referral_code: refCode || null,
    };

    try {
      const jobRes = await fetch(`${API_URL}/api/public/market-xray/jobs`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(reqBody),
      });
      if (jobRes.ok) {
        const { job_id } = await jobRes.json();
        if (job_id) {
          for (let attempt = 0; attempt < 90; attempt += 1) {
            await new Promise((r) => setTimeout(r, 1100));
            const stRes = await fetch(`${API_URL}/api/public/market-xray/jobs/${encodeURIComponent(job_id)}`);
            if (!stRes.ok) continue;
            const st = await stRes.json();
            if (typeof st.pct === "number") setProgressPct(st.pct);
            if (st.stage) setProgressStage(st.stage);
            if (st.status === "done" && st.result) {
              setResult(st.result as XRayApiResponse);
              return;
            }
            if (st.status === "error") {
              throw new Error(st.error || "Não foi possível gerar o Raio-X neste instante.");
            }
          }
          throw new Error("Tempo limite excedido na coleta. Tente novamente.");
        }
      }

      const res = await fetch(`${API_URL}/api/public/market-xray`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(reqBody),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Não foi possível gerar o Raio-X neste instante.");
      }
      const data: XRayApiResponse = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(
        err?.message ||
          "Não foi possível conectar ao motor do Raio-X. Verifique sua conexão e tente novamente."
      );
    } finally {
      setLoading(false);
      setProgressStage("");
      setProgressPct(0);
    }
  };

  const handleCopyShareLink = () => {
    if (!result || !result.share_token || typeof window === "undefined") return;
    const url = `${window.location.origin}${result.share_path}`;
    navigator.clipboard?.writeText(url);
    setCopiedLink(true);
    setTimeout(() => setCopiedLink(false), 2200);
  };

  const handleCopyFullScript = () => {
    if (!result) return;
    const blocks = result.diagnostic.ready_to_record_script?.blocks;
    const text = blocks?.length
      ? blocks.map((b) => `[${b.stage}]\n${b.spoken_copy}`).join("\n\n")
      : result.diagnostic.weekly_commercial_angle.structure.join("\n");
    navigator.clipboard?.writeText(text);
    setCopiedScript(true);
    setTimeout(() => setCopiedScript(false), 2200);
  };

  const handleCopyWhatsappScript = () => {
    const wa = result?.diagnostic.whatsapp_closing_playbook;
    if (!wa) return;
    const text = `1ª Resposta (${wa.cta_keyword}):\n${wa.opening_reply}\n\nPergunta de Qualificação:\n${wa.qualifying_question}\n\nInversão de Risco / Bônus:\n${wa.risk_reversal_offer}`;
    navigator.clipboard?.writeText(text);
    setCopiedWhatsapp(true);
    setTimeout(() => setCopiedWhatsapp(false), 2200);
  };

  const pdfHref = result?.pdf_download_path
    ? `${API_URL}${result.pdf_download_path}`
    : result?.share_token
    ? `${API_URL}/api/public/market-xray/${result.share_token}/pdf`
    : null;

  return (
    <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/16 shadow-[0_36px_90px_-30px_rgba(10,10,12,0.24)] overflow-hidden">
      {/* Cabeçalho Soberano */}
      <div className="px-6 sm:px-9 py-7 bg-[#111113] text-[#FAF8F4] border-b border-[#C7A96F]/35 flex flex-col lg:flex-row lg:items-center justify-between gap-5">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.18em] text-[#C7A96F] font-bold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            ESTUDO GRATUITO · RAIO-X DE MERCADO + PDF DIAGRAMADO
          </div>
          {!compactHeader && (
            <h3 className="font-abhaya text-2xl sm:text-4xl font-bold text-[#FAF8F4] leading-tight">
              Receba agora o Estudo Estratégico do seu negócio — na tela e em PDF no seu e-mail.
            </h3>
          )}
          <p className="text-xs sm:text-sm text-[#FAF8F4]/80 max-w-3xl leading-relaxed">
            Entregamos o ouro antes de pedir 1 centavo:{" "}
            <strong className="text-[#FAF8F4]">Tese de Oceano Azul + Matriz ERRC</strong>,{" "}
            <strong className="text-[#FAF8F4]">as 3 objeções ocultas do seu comprador</strong>,{" "}
            <strong className="text-[#C7A96F]">roteiro palavra por palavra do Swipe File</strong>,{" "}
            <strong className="text-[#FAF8F4]">script de fechamento no WhatsApp</strong> e{" "}
            <strong className="text-[#FAF8F4]">plano de 72h</strong>.
          </p>
        </div>

        <div className="shrink-0 flex flex-col items-start lg:items-end gap-1.5 font-mono text-[10px] text-[#FAF8F4]/75">
          <span className="px-3.5 py-1.5 rounded-full bg-[#C7A96F] text-[#090909] font-bold uppercase inline-flex items-center gap-1.5">
            <FileText className="w-3.5 h-3.5" />
            Inclui Download em PDF + Envio por E-mail
          </span>
          <span>100% gratuito · Sem cartão de crédito</span>
        </div>
      </div>

      {/* Formulário de Captura Qualificada */}
      <div className="p-6 sm:p-9 bg-[#FAF8F4]/85 border-b border-[#3E2B1E]/12 space-y-6">
        <div className="space-y-3">
          <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8A6832] font-bold block">
            1. Escolha pelo setor (16 Macro-Nichos × 148 Subnichos) ou clique em um atalho:
          </span>
          {macroCatalog.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <select
                value={macroSlug}
                onChange={(e) => {
                  const val = e.target.value;
                  setMacroSlug(val);
                  setSubnicheSlug("");
                  if (val === "outro") setSegment("");
                }}
                className="w-full px-4 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-xs font-semibold text-[#090909] focus:outline-none focus:border-[#8A6832]"
              >
                <option value="">Selecionar Macro-Nicho (16 setores)…</option>
                {macroCatalog.map((m) => (
                  <option key={m.macro_slug} value={m.macro_slug}>
                    {m.macro_label}
                  </option>
                ))}
                <option value="outro">Outro (digitar especialidade livre)</option>
              </select>

              <select
                value={subnicheSlug}
                disabled={!selectedMacroObj}
                onChange={(e) => {
                  const sVal = e.target.value;
                  setSubnicheSlug(sVal);
                  if (sVal && sVal !== "outro") {
                    const found = selectedMacroObj?.subniches.find((x) => x.slug === sVal);
                    if (found) setSegment(found.label);
                  } else if (sVal === "outro") {
                    setSegment("");
                  }
                }}
                className="w-full px-4 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-xs font-semibold text-[#090909] focus:outline-none focus:border-[#8A6832] disabled:opacity-50"
              >
                <option value="">
                  {selectedMacroObj ? "Escolher Subnicho exato…" : "Selecione o Macro-Nicho primeiro"}
                </option>
                {selectedMacroObj?.subniches.map((s) => (
                  <option key={s.slug} value={s.slug}>
                    {s.full_name || s.label}
                  </option>
                ))}
                {selectedMacroObj && <option value="outro">Outro dentro deste setor…</option>}
              </select>
            </div>
          )}

          <div className="flex flex-wrap gap-1.5">
            {suggestedSegments.map((item) => {
              const isSelected = segment.toLowerCase() === item.toLowerCase();
              return (
                <button
                  key={item}
                  type="button"
                  onClick={() => {
                    setSegment(item);
                    setMacroSlug("");
                    setSubnicheSlug("");
                  }}
                  className={`px-3 py-1.5 rounded-full text-[11px] font-semibold transition-all cursor-pointer border ${
                    isSelected
                      ? "bg-[#111113] text-[#C7A96F] border-[#111113]"
                      : "bg-[#FFFFFF] text-[#56463A] border-[#3E2B1E]/14 hover:border-[#8A6832] hover:text-[#090909]"
                  }`}
                >
                  {item}
                </button>
              );
            })}
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Linha 1: Dados do Negócio */}
          <div className="grid grid-cols-1 md:grid-cols-12 gap-3.5">
            <div className="md:col-span-5 space-y-1.5">
              <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                Segmento ou Especialidade *
              </label>
              <input
                type="text"
                required
                value={segment}
                onChange={(e) => setSegment(e.target.value)}
                placeholder="Ex.: Odontologia Estética, Direito Tributário..."
                className="w-full px-4 py-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-sm text-[#090909] font-medium focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div className="md:col-span-4 space-y-1.5">
              <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                Nome da Marca / Clínica / Escritório *
              </label>
              <input
                type="text"
                required
                value={businessName}
                onChange={(e) => setBusinessName(e.target.value)}
                placeholder="Ex.: Clínica Aurora, Vértice Advisory..."
                className="w-full px-4 py-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-sm text-[#090909] font-medium focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div className="md:col-span-3 space-y-1.5">
              <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                Cidade / Abrangência
              </label>
              <input
                type="text"
                value={cityOrScope}
                onChange={(e) => setCityOrScope(e.target.value)}
                placeholder="Ex.: São Paulo, Curitiba, Brasil"
                className="w-full px-4 py-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-sm text-[#090909] focus:outline-none focus:border-[#8A6832]"
              />
            </div>
          </div>

          {/* Linha 2: Captura do Lead para Envio do PDF & Campanhas */}
          <div className="p-4 sm:p-5 rounded-2xl bg-[#FFFFFF] border border-[#8A6832]/30 space-y-3.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8A6832] font-bold">
                2. ONDE DEVEMOS ENTREGAR SEU ESTUDO EM PDF E ROTEIRO PRONTO?
              </span>
              <span className="font-mono text-[10px] text-[#6E5D4F]">
                Liberação imediata na tela + envio automático em PDF
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-12 gap-3.5">
              <div className="md:col-span-3 space-y-1.5">
                <label className="flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                  <User className="w-3 h-3 text-[#8A6832]" /> Seu Nome *
                </label>
                <input
                  type="text"
                  required
                  value={leadName}
                  onChange={(e) => setLeadName(e.target.value)}
                  placeholder="Como chamamos você?"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 text-sm text-[#090909] focus:outline-none focus:border-[#8A6832]"
                />
              </div>

              <div className="md:col-span-4 space-y-1.5">
                <label className="flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                  <Mail className="w-3 h-3 text-[#8A6832]" /> Seu Melhor E-mail (recebe o PDF) *
                </label>
                <input
                  type="email"
                  required
                  value={contactEmail}
                  onChange={(e) => setContactEmail(e.target.value)}
                  placeholder="voce@suaempresa.com.br"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 text-sm text-[#090909] focus:outline-none focus:border-[#8A6832]"
                />
              </div>

              <div className="md:col-span-3 space-y-1.5">
                <label className="flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                  <Phone className="w-3 h-3 text-[#8A6832]" /> WhatsApp com DDD *
                </label>
                <input
                  type="tel"
                  required
                  value={contactWhatsapp}
                  onChange={(e) => setContactWhatsapp(e.target.value)}
                  placeholder="(11) 99999-9999"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 text-sm text-[#090909] focus:outline-none focus:border-[#8A6832]"
                />
              </div>

              <div className="md:col-span-2 space-y-1.5">
                <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold">
                  @Instagram (opc.)
                </label>
                <input
                  type="text"
                  value={handleOrUrl}
                  onChange={(e) => setHandleOrUrl(e.target.value)}
                  placeholder="@suamarca"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 text-sm text-[#090909] focus:outline-none focus:border-[#8A6832]"
                />
              </div>
            </div>
          </div>

          {loading && (
            <div className="rounded-xl bg-[#FFFFFF] border border-[#8A6832]/30 p-4 space-y-2">
              <div className="flex items-center justify-between text-xs font-semibold text-[#261810]">
                <span>{progressStage || "Processando coleta pública e análise de mercado…"}</span>
                <span className="font-mono text-[#8A6832]">{progressPct}%</span>
              </div>
              <div className="w-full h-2 rounded-full bg-[#FAF8F4] overflow-hidden border border-[#3E2B1E]/10">
                <div
                  className="h-full bg-[#C7A96F] transition-all duration-500"
                  style={{ width: `${Math.max(8, progressPct)}%` }}
                />
              </div>
            </div>
          )}

          {error && (
            <p className="text-xs font-semibold text-red-700 bg-red-50 border border-red-200 rounded-xl px-4 py-3">
              {error}
            </p>
          )}

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-1">
            <p className="text-[11px] text-[#6E5D4F] flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-[#8A6832] shrink-0" />
              Seus dados são protegidos sob LGPD. O Estudo em PDF é gerado sob medida na hora.
            </p>

            <button
              type="submit"
              disabled={loading}
              className="shrink-0 px-8 py-4 rounded-full bg-[#111113] hover:bg-[#261810] text-[#FAF8F4] text-xs sm:text-sm font-bold inline-flex items-center justify-center gap-2.5 shadow-lg transition-all cursor-pointer disabled:opacity-60"
            >
              <Radar className={`w-4 h-4 text-[#C7A96F] ${loading ? "animate-spin" : ""}`} />
              {loading
                ? "Construindo seu Estudo e diagramando o PDF..."
                : "Gerar Meu Raio-X + Baixar PDF Grátis"}
              <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
            </button>
          </div>
        </form>
      </div>

      {/* =======================================================================
          RESULTADO COMPLETO: ENTREGANDO O OURO + DOWNLOAD DO PDF
          ======================================================================= */}
      {result && (
        <div className="p-6 sm:p-9 bg-[#FFFFFF] space-y-8 animate-fade-in-up">
          {/* Barra Executiva de Ações + Download Direto do PDF */}
          <div className="rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/50 p-5 sm:p-6 flex flex-col xl:flex-row xl:items-center justify-between gap-5">
            <div className="space-y-1">
              <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.18em] text-emerald-400 font-bold">
                <Check className="w-3.5 h-3.5" />
                SEU RAIO-X ESTÁ PRONTO · TAMBÉM ENVIAMOS O PDF PARA {contactEmail.toLowerCase()}
              </div>
              <h4 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4]">
                {result.diagnostic.business_name} · {result.diagnostic.segment}{" "}
                <span className="text-[#C7A96F]">({result.diagnostic.city_or_scope})</span>
              </h4>
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              {pdfHref && (
                <a
                  href={pdfHref}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 px-5 py-3 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold shadow-md transition-all"
                >
                  <Download className="w-4 h-4" />
                  Baixar Estudo em PDF
                </a>
              )}

              {result.share_token && (
                <>
                  <button
                    type="button"
                    onClick={handleCopyShareLink}
                    className="inline-flex items-center gap-1.5 px-4 py-3 rounded-full border border-[#FAF8F4]/20 bg-[#1C1C20] hover:border-[#C7A96F] text-xs font-semibold text-[#FAF8F4] cursor-pointer transition-colors"
                  >
                    {copiedLink ? (
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                    ) : (
                      <Copy className="w-3.5 h-3.5 text-[#C7A96F]" />
                    )}
                    {copiedLink ? "Link copiado!" : "Copiar link"}
                  </button>
                  <Link
                    href={result.share_path}
                    className="inline-flex items-center gap-1.5 px-4 py-3 rounded-full bg-[#1C1C20] hover:bg-[#28282E] border border-[#FAF8F4]/15 text-[#FAF8F4] text-xs font-semibold transition-colors"
                  >
                    <Share2 className="w-3.5 h-3.5 text-[#C7A96F]" />
                    Página pública
                  </Link>
                </>
              )}
            </div>
          </div>

          {/* 0. Telemetria Real de Fontes & Radiografia Setorial */}
          {result.diagnostic.source_telemetry && (
            <div className="rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/30 p-4 sm:p-5 flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs">
              <div className="space-y-1">
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#C7A96F] font-bold block">
                  Telemetria Real · Memória Viva + Coleta Pontual ({result.diagnostic.source_telemetry.elapsed_s ?? "—"}s)
                </span>
                <p className="text-[#FAF8F4]/85">
                  {result.diagnostic.source_telemetry.memory?.warm_signals ?? 0} sinais do subnicho +{" "}
                  {result.diagnostic.source_telemetry.memory?.new_signals_from_praca ?? 0} sinais novos da praça
                </p>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {(result.diagnostic.source_telemetry.sources || [])
                  .filter((s) => s.items > 0)
                  .map((s) => (
                    <span
                      key={s.source}
                      className="px-2.5 py-1 rounded-full bg-[#1C1C20] border border-[#C7A96F]/30 font-mono text-[10px] text-[#FAF8F4]"
                    >
                      {s.source} · {s.items}
                    </span>
                  ))}
              </div>
            </div>
          )}

          {result.diagnostic.sector_intelligence && (
            <div className="rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/14 p-5 sm:p-6 space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                <div className="p-3.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10">
                  <div className="font-mono text-[9px] uppercase tracking-wider text-[#8A6832] font-bold">
                    Seu segmento
                  </div>
                  <div className="text-xs font-bold text-[#090909] mt-1">
                    {result.diagnostic.sector_intelligence.canonical_subniche}
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10">
                  <div className="font-mono text-[9px] uppercase tracking-wider text-[#8A6832] font-bold">
                    Maturidade do mercado
                  </div>
                  <div className="text-xs font-bold text-[#090909] mt-1">
                    {result.diagnostic.sector_intelligence.sophistication_label}
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10">
                  <div className="font-mono text-[9px] uppercase tracking-wider text-[#8A6832] font-bold">
                    Tickets praticados
                  </div>
                  <div className="text-xs font-bold text-[#090909] mt-1">
                    {result.diagnostic.sector_intelligence.typical_price_bands.join(" · ")}
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10">
                  <div className="font-mono text-[9px] uppercase tracking-wider text-[#8A6832] font-bold">
                    Regras do seu conselho
                  </div>
                  <div className="text-xs font-bold text-[#090909] mt-1">
                    {result.diagnostic.sector_intelligence.regulatory_body}
                  </div>
                </div>
              </div>
              <p className="text-xs text-[#56463A] leading-relaxed border-t border-[#3E2B1E]/10 pt-3">
                <strong className="text-[#261810]">Como esse mercado funciona:</strong>{" "}
                {result.diagnostic.sector_intelligence.porter_diagnosis}
              </p>
            </div>
          )}

          {/* Grid Principal: Posicionamento + ERRC | Ponto Cego */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* 01. Posicionamento + ERRC */}
            <div className="lg:col-span-7 rounded-2xl border border-[#3E2B1E]/14 bg-[#FAF8F4] p-6 space-y-4">
              <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                <Compass className="w-4 h-4" />
                01 · Onde você pode se posicionar
              </div>
              <h5 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909] leading-snug">
                {result.diagnostic.positioning_opportunity.title}
              </h5>
              <p className="text-xs sm:text-sm text-[#3E2B1E] leading-relaxed">
                {result.diagnostic.positioning_opportunity.summary}
              </p>

              {result.diagnostic.errc_action_plan && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-2">
                  {[
                    { k: "eliminar", label: "PARAR DE FAZER", tone: "text-red-800" },
                    { k: "reduzir", label: "TIRAR ATRITO", tone: "text-[#6E5D4F]" },
                    { k: "elevar", label: "MOSTRAR PROVA", tone: "text-[#8A6832]" },
                    { k: "criar", label: "CRIAR (SEU DIFERENCIAL)", tone: "text-emerald-800" },
                  ].map(({ k, label, tone }) => {
                    const val = (result.diagnostic.errc_action_plan as Record<string, string>)?.[k];
                    if (!val) return null;
                    return (
                      <div
                        key={k}
                        className="p-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10 space-y-1"
                      >
                        <span className={`font-mono text-[9px] font-bold uppercase ${tone}`}>
                          {label}
                        </span>
                        <p className="text-xs text-[#261810] leading-snug">{val}</p>
                      </div>
                    );
                  })}
                </div>
              )}

              <div className="pt-3 border-t border-[#3E2B1E]/10 space-y-1.5">
                <p className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#6E5D4F]">
                  Frases que todo concorrente repete (e o cliente já ignora):
                </p>
                <ul className="space-y-1 text-xs text-[#56463A] list-disc pl-4">
                  {result.diagnostic.positioning_opportunity.saturated_promises_to_avoid.map(
                    (item, i) => (
                      <li key={i}>{item}</li>
                    )
                  )}
                </ul>
              </div>
            </div>

            {/* 02. Ponto Cego Competitivo + Concorrentes Reais do Google Maps + Plano 72h */}
            <div className="lg:col-span-5 space-y-6">
              {result.diagnostic.market_snapshot?.local_competitors &&
                result.diagnostic.market_snapshot.local_competitors.length > 0 && (
                  <div className="rounded-2xl border border-[#3E2B1E]/14 bg-[#FAF8F4] p-5 space-y-3">
                    <div className="font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                      Concorrentes Reais na Sua Praça (Google Maps)
                    </div>
                    <div className="space-y-2.5">
                      {result.diagnostic.market_snapshot.local_competitors.slice(0, 4).map((c, idx) => (
                        <div
                          key={idx}
                          className="p-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10 space-y-1 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2 font-bold text-[#090909]">
                            <span className="truncate">{c.name}</span>
                            {c.rating != null && (
                              <span className="shrink-0 font-mono text-[10px] text-[#8A6832]">
                                ★ {c.rating} ({c.reviews ?? 0})
                              </span>
                            )}
                          </div>
                          {c.observed_promise && (
                            <p className="text-[11px] text-[#56463A] line-clamp-2">
                              Site: “{c.observed_promise}”
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              <div className="rounded-2xl border border-[#3E2B1E]/14 bg-[#FAF8F4] p-6 space-y-3.5">
                <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                  <Eye className="w-4 h-4" />
                  02 · O que seus concorrentes deixam sem resposta
                </div>
                <h5 className="font-abhaya text-2xl font-bold text-[#090909] leading-snug">
                  {result.diagnostic.competitor_blindspot.title}
                </h5>
                <p className="text-xs sm:text-sm text-[#3E2B1E] leading-relaxed">
                  {result.diagnostic.competitor_blindspot.summary}
                </p>
                <div className="p-4 rounded-xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 text-xs leading-relaxed">
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#C7A96F] font-bold block mb-1">
                    O que fazer esta semana:
                  </span>
                  {result.diagnostic.competitor_blindspot.strategic_warning}
                </div>
              </div>

              {result.diagnostic.quick_win_72h && result.diagnostic.quick_win_72h.length > 0 && (
                <div className="rounded-2xl border border-[#8A6832]/30 bg-[#FFFFFF] p-6 space-y-3">
                  <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                    <Zap className="w-4 h-4" />
                    Seus próximos 3 dias
                  </div>
                  <ol className="space-y-2.5 text-xs text-[#261810] leading-relaxed">
                    {result.diagnostic.quick_win_72h.map((step, i) => (
                      <li
                        key={i}
                        className="p-3 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/10 font-medium"
                      >
                        {step}
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </div>

          {/* 03. Persona Real: Falas Literais, Léxico Monroe & Objeções */}
          <div className="rounded-2xl border border-[#3E2B1E]/14 bg-[#FAF8F4] p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                <MessageSquareWarning className="w-4 h-4" />
                03 · Persona Real (Falas Literais & Léxico Capturado)
              </div>
              {result.diagnostic.persona_snapshot?.lexicon_top &&
                result.diagnostic.persona_snapshot.lexicon_top.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {result.diagnostic.persona_snapshot.lexicon_top.slice(0, 5).map((term, i) => (
                      <span
                        key={i}
                        className="px-2.5 py-0.5 rounded-full bg-[#FFFFFF] border border-[#8A6832]/30 font-mono text-[10px] text-[#261810]"
                      >
                        {term}
                      </span>
                    ))}
                  </div>
                )}
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {result.diagnostic.top_audience_pains.map((p) => (
                <div
                  key={p.rank}
                  className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-3"
                >
                  <div className="space-y-2.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="inline-block px-2.5 py-0.5 rounded bg-[#111113] text-[#C7A96F] font-mono text-[10px] font-bold">
                        OBJEÇÃO #{p.rank}
                      </span>
                      {p.evidence_code && p.evidence_code !== "N/A" && (
                        <span className="px-2 py-0.5 rounded bg-[#FAF8F4] border border-[#8A6832]/30 font-mono text-[9px] font-bold text-[#8A6832]">
                          [{p.evidence_code}] · {p.source_platform || "web"}
                        </span>
                      )}
                    </div>
                    <h6 className="font-abhaya text-xl font-bold text-[#090909] leading-snug">
                      {p.pain}
                    </h6>
                    {p.buyer_inner_monologue && (
                      <p className="text-xs italic text-[#261810] bg-[#FAF8F4] p-3 rounded-xl border-l-2 border-[#8A6832]">
                        “{p.buyer_inner_monologue}”
                      </p>
                    )}
                    <p className="text-[11px] text-[#56463A] leading-relaxed">
                      <strong className="text-[#261810]">Impacto no caixa:</strong>{" "}
                      {p.commercial_impact}
                    </p>
                  </div>
                  {p.antidote && (
                    <div className="pt-2.5 border-t border-[#3E2B1E]/10 text-[11px] text-[#261810] leading-relaxed">
                      <strong className="text-[#8A6832] uppercase font-mono text-[10px] block">
                        Como responder:
                      </strong>
                      {p.antidote}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* 04. Amostra Real do Estúdio 50/50 + 05. Playbook WhatsApp */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 rounded-2xl border-2 border-[#C7A96F]/55 bg-[#FFFFFF] p-6 space-y-4 shadow-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                  <BookOpen className="w-4 h-4" />
                  04 · Amostra Real do Estúdio 50/50 (Reels)
                </div>
                <button
                  type="button"
                  onClick={handleCopyFullScript}
                  className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-[#111113] text-[#C7A96F] font-mono text-[10px] font-bold cursor-pointer hover:bg-[#261810] transition-colors"
                >
                  {copiedScript ? (
                    <>
                      <Check className="w-3 h-3 text-emerald-400" /> Roteiro Copiado!
                    </>
                  ) : (
                    <>
                      <Copy className="w-3 h-3" /> Copiar Estrutura 50/50
                    </>
                  )}
                </button>
              </div>

              <div>
                <h5 className="font-abhaya text-2xl font-bold text-[#090909]">
                  {result.diagnostic.weekly_commercial_angle.title}
                </h5>
                {result.diagnostic.ready_to_record_script && (
                  <p className="text-xs text-[#6E5D4F] mt-1">
                    <strong className="text-[#261810]">
                      {result.diagnostic.ready_to_record_script.swipe_reference}:
                    </strong>{" "}
                    {result.diagnostic.ready_to_record_script.why_this_structure_works}
                  </p>
                )}
                {result.diagnostic.studio_sample?.human_slots_note && (
                  <p className="mt-2 p-2.5 rounded-xl bg-[#FAF8F4] border border-[#8A6832]/25 text-[11px] text-[#261810]">
                    {result.diagnostic.studio_sample.human_slots_note}
                  </p>
                )}
              </div>

              <div className="space-y-3">
                {result.diagnostic.ready_to_record_script?.blocks?.length ? (
                  result.diagnostic.ready_to_record_script.blocks.map((b, idx) => {
                    const isIdentity = b.role === "identity_50";
                    return (
                      <div
                        key={idx}
                        className={`p-4 rounded-xl border space-y-1.5 ${
                          isIdentity
                            ? "bg-[#111113] text-[#FAF8F4] border-[#C7A96F]"
                            : "bg-[#FAF8F4] text-[#090909] border-[#3E2B1E]/12 border-l-4 border-l-[#8A6832]"
                        }`}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span
                            className={`font-mono text-[10px] font-bold uppercase tracking-wider ${
                              isIdentity ? "text-[#C7A96F]" : "text-[#8A6832]"
                            }`}
                          >
                            {b.stage}
                          </span>
                          <span
                            className={`px-2 py-0.5 rounded font-mono text-[9px] font-bold uppercase ${
                              isIdentity
                                ? "bg-[#C7A96F] text-[#090909]"
                                : "bg-[#FFFFFF] border border-[#3E2B1E]/15 text-[#56463A]"
                            }`}
                          >
                            {isIdentity ? "Sua Identidade (Preencha)" : `Estrutura Swipe 50%${b.evidence_code ? ` · [${b.evidence_code}]` : ""}`}
                          </span>
                        </div>
                        <p className="text-xs sm:text-sm font-medium leading-relaxed">
                          {b.spoken_copy}
                        </p>
                      </div>
                    );
                  })
                ) : (
                  <ol className="space-y-2 text-xs text-[#3E2B1E] list-decimal pl-4">
                    {result.diagnostic.weekly_commercial_angle.structure.map((s, idx) => (
                      <li key={idx}>{s}</li>
                    ))}
                  </ol>
                )}
              </div>

              {result.diagnostic.studio_sample?.caption?.hook_line && (
                <div className="p-4 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/14 space-y-1.5 text-xs">
                  <div className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    Legenda Estruturada · {result.diagnostic.studio_sample.caption.template}
                  </div>
                  <p className="font-bold text-[#090909]">{result.diagnostic.studio_sample.caption.hook_line}</p>
                  <p className="text-[#56463A] whitespace-pre-line">{result.diagnostic.studio_sample.caption.body}</p>
                  <p className="font-semibold text-[#8A6832]">{result.diagnostic.studio_sample.caption.cta_line}</p>
                </div>
              )}

              {result.diagnostic.studio_sample?.art_direction?.summary && (
                <div className="p-4 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/14 space-y-1.5 text-[11px] text-[#56463A]">
                  <div className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    Direção de Arte & Checklist Visual
                  </div>
                  <p>{result.diagnostic.studio_sample.art_direction.summary}</p>
                </div>
              )}
            </div>

            {/* 05. Playbook Sniper de Fechamento no WhatsApp */}
            {result.diagnostic.whatsapp_closing_playbook && (
              <div className="lg:col-span-5 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 p-6 flex flex-col justify-between space-y-5">
                <div className="space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#C7A96F]">
                      <MessageCircle className="w-4 h-4" />
                      05 · Como conduzir a conversa no WhatsApp
                    </div>
                    <button
                      type="button"
                      onClick={handleCopyWhatsappScript}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#1C1C20] border border-[#C7A96F]/35 text-[#C7A96F] font-mono text-[10px] font-bold cursor-pointer hover:bg-[#26262C]"
                    >
                      {copiedWhatsapp ? (
                        <>
                          <Check className="w-3 h-3 text-emerald-400" /> Copiado
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" /> Copiar Script
                        </>
                      )}
                    </button>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/10 space-y-1">
                    <span className="font-mono text-[9px] uppercase tracking-wider text-[#C7A96F] font-bold">
                      1ª Resposta Quando Enviarem “
                      {result.diagnostic.whatsapp_closing_playbook.cta_keyword}”
                    </span>
                    <p className="text-xs text-[#FAF8F4]/90 leading-relaxed">
                      “{result.diagnostic.whatsapp_closing_playbook.opening_reply}”
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/10 space-y-1">
                    <span className="font-mono text-[9px] uppercase tracking-wider text-[#C7A96F] font-bold">
                      A pergunta que separa curioso de comprador
                    </span>
                    <p className="text-xs text-[#FAF8F4]/90 leading-relaxed">
                      “{result.diagnostic.whatsapp_closing_playbook.qualifying_question}”
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#C7A96F]/14 border border-[#C7A96F]/35 space-y-1">
                    <span className="font-mono text-[9px] uppercase tracking-wider text-[#C7A96F] font-bold">
                      Como dar segurança sem baixar o preço
                    </span>
                    <p className="text-xs text-[#FAF8F4] leading-relaxed">
                      {result.diagnostic.whatsapp_closing_playbook.risk_reversal_offer}
                    </p>
                  </div>
                </div>

                {pdfHref && (
                  <a
                    href={pdfHref}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full py-3.5 px-5 rounded-full bg-[#FAF8F4] hover:bg-[#FFFFFF] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all"
                  >
                    <Download className="w-4 h-4 text-[#8A6832]" />
                    Salvar Este Estudo Inteiro em PDF
                  </a>
                )}
              </div>
            )}
          </div>

          {/* Ponte de Conversão Irresistível: O Ouro Gratuito vs. A Sala Completa */}
          <div className="rounded-3xl bg-[#111113] text-[#FAF8F4] border-2 border-[#C7A96F] p-6 sm:p-9 space-y-6 shadow-xl">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
              <div className="space-y-2.5 max-w-2xl">
                <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
                  <Lock className="w-3.5 h-3.5" />
                  ISSO FOI SÓ A AMOSTRA
                </div>
                <h5 className="font-abhaya text-2xl sm:text-4xl font-bold text-[#FAF8F4] leading-tight">
                  Imagine isso feito com os seus concorrentes de verdade, <span className="text-[#C7A96F]">com a fonte de cada conclusão</span>, todo mês.</h5>
                <p className="text-xs sm:text-sm text-[#FAF8F4]/80 leading-relaxed">
                  {result.diagnostic.sample_transparency.note}
                </p>
              </div>

              <div className="shrink-0 flex flex-col gap-2.5 w-full lg:w-auto">
                <Link
                  href={`/trial?plan=growth${refCode ? `&ref=${encodeURIComponent(refCode)}` : ""}`}
                  className="px-8 py-4 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs sm:text-sm font-bold inline-flex items-center justify-center gap-2 shadow-lg transition-all"
                >
                  Ativar 7 dias completos sem cartão
                  <ArrowRight className="w-4 h-4" />
                </Link>
                <a
                  href="#planos"
                  className="text-center font-mono text-[11px] text-[#FAF8F4]/75 hover:text-[#C7A96F] underline underline-offset-4 transition-colors"
                >
                  ou ver planos a partir de R$ 49/mês
                </a>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 pt-4 border-t border-[#FAF8F4]/12 text-[11px] text-[#FAF8F4]/85">
              <div className="p-3 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/8">
                <strong className="text-[#C7A96F] block font-mono text-[10px] uppercase">
                  + 9 Fontes Ao Vivo
                </strong>
                YouTube, Reclame Aqui, Amazon, Reddit, Google, GMN, X, IG e TikTok.
              </div>
              <div className="p-3 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/8">
                <strong className="text-[#C7A96F] block font-mono text-[10px] uppercase">
                  + Red Team & [E001]
                </strong>
                Cada afirmação auditada com prova clicável e Anexo H estatístico.
              </div>
              <div className="p-3 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/8">
                <strong className="text-[#C7A96F] block font-mono text-[10px] uppercase">
                  + Radar 24h & Intl
                </strong>
                Tendências EUA/Europa/Ásia antes de saturarem no Brasil.
              </div>
              <div className="p-3 rounded-xl bg-[#1A1A1E] border border-[#FAF8F4]/8">
                <strong className="text-[#C7A96F] block font-mono text-[10px] uppercase">
                  + {SWIPE_VERIFIED_FLOOR}+ Cartas Clássicas
                </strong>
                Estúdio 85/15 completo + Brand Guard + rastreio de WhatsApp.
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
