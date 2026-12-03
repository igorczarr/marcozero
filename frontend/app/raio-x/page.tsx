"use client";

import React, { Suspense, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  Check,
  Compass,
  Copy,
  Eye,
  MessageSquareWarning,
  Share2,
  ShieldCheck,
  Sparkles,
  Target,
} from "lucide-react";

interface XRayResult {
  share_token: string;
  share_path: string;
  diagnostic: {
    business_name: string;
    segment: string;
    city_or_scope: string;
    positioning_opportunity: {
      title: string;
      summary: string;
      saturated_promises_to_avoid: string[];
    };
    top_audience_pains: Array<{
      rank: string;
      pain: string;
      commercial_impact: string;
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
    sample_transparency: {
      note: string;
    };
  };
}

function MarketXRayContent() {
  const searchParams = useSearchParams();
  const refCode = searchParams.get("ref") || "";

  const [segment, setSegment] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [cityOrScope, setCityOrScope] = useState("Brasil");
  const [handleOrUrl, setHandleOrUrl] = useState("");
  const [contactEmail, setContactEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<XRayResult | null>(null);
  const [copiedLink, setCopiedLink] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (segment.trim().length < 2 || businessName.trim().length < 2) {
      setError("Informe seu segmento e o nome do seu negócio.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/public/market-xray`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          segment: segment.trim(),
          business_name: businessName.trim(),
          city_or_scope: cityOrScope.trim() || "Brasil",
          handle_or_url: handleOrUrl.trim(),
          contact_email: contactEmail.trim() || null,
          referral_code: refCode || null,
        }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Não foi possível gerar o Raio-X agora.");
      }
      const data: XRayResult = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err?.message || "Erro ao conectar com o servidor.");
    } finally {
      setLoading(false);
    }
  };

  const handleCopyShareLink = () => {
    if (!result || typeof window === "undefined") return;
    const url = `${window.location.origin}${result.share_path}`;
    navigator.clipboard?.writeText(url);
    setCopiedLink(true);
    setTimeout(() => setCopiedLink(false), 2200);
  };

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-[#090909] font-montserrat">
      {/* Header Simples */}
      <header className="border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/90 backdrop-blur-md sticky top-0 z-30">
        <div className="max-w-5xl mx-auto px-5 h-16 flex items-center justify-between">
          <Link href="/" className="font-abhaya text-2xl font-bold tracking-tight text-[#090909]">
            marco zero.
          </Link>
          <div className="flex items-center gap-3">
            <Link
              href="/login"
              className="text-xs font-semibold text-[#56463A] hover:text-[#090909] px-3 py-2"
            >
              Entrar
            </Link>
            <Link
              href={`/trial${refCode ? `?ref=${encodeURIComponent(refCode)}` : ""}`}
              className="px-4 py-2 rounded-full bg-[#111113] text-[#FAF8F4] text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-[#261810]"
            >
              Criar conta
              <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-5 py-12 space-y-10">
        {/* Hero do Raio-X */}
        <section className="text-center max-w-3xl mx-auto space-y-4">
          <span className="inline-flex items-center gap-1.5 px-3.5 py-1 rounded-full bg-[#C7A96F]/15 border border-[#C7A96F]/35 text-[11px] font-bold uppercase tracking-widest text-[#8A6832]">
            <Sparkles className="w-3.5 h-3.5" />
            Diagnóstico Gratuito · Raio-X de Mercado
          </span>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold leading-tight text-[#090909]">
            Descubra o que seu mercado está demandando e o que seus concorrentes ignoram.
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
            Informe seu segmento e receba em segundos um diagnóstico inicial com oportunidade de
            posicionamento, dores reais da audiência, ponto cego competitivo e uma pauta comercial
            pronta para testar.
          </p>
        </section>

        {/* Formulário */}
        <section className="max-w-2xl mx-auto rounded-3xl border border-[#3E2B1E]/15 bg-white p-6 sm:p-8 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold uppercase tracking-wider text-[#56463A]">
                  Seu Segmento ou Especialidade *
                </label>
                <input
                  type="text"
                  required
                  value={segment}
                  onChange={(e) => setSegment(e.target.value)}
                  placeholder="Ex.: Odontologia Estética, Advocacia..."
                  className="w-full px-4 py-3 rounded-xl border border-[#3E2B1E]/20 bg-[#FAF8F4] text-sm focus:outline-none focus:border-[#8A6832]"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-bold uppercase tracking-wider text-[#56463A]">
                  Nome do Negócio / Marca *
                </label>
                <input
                  type="text"
                  required
                  value={businessName}
                  onChange={(e) => setBusinessName(e.target.value)}
                  placeholder="Ex.: Clínica Aurora, Agência Vértice..."
                  className="w-full px-4 py-3 rounded-xl border border-[#3E2B1E]/20 bg-[#FAF8F4] text-sm focus:outline-none focus:border-[#8A6832]"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold uppercase tracking-wider text-[#56463A]">
                  Cidade ou Abrangência
                </label>
                <input
                  type="text"
                  value={cityOrScope}
                  onChange={(e) => setCityOrScope(e.target.value)}
                  placeholder="Ex.: São Paulo, Brasil"
                  className="w-full px-4 py-2.5 rounded-xl border border-[#3E2B1E]/20 bg-[#FAF8F4] text-sm focus:outline-none focus:border-[#8A6832]"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-bold uppercase tracking-wider text-[#56463A]">
                  @Instagram ou Site
                </label>
                <input
                  type="text"
                  value={handleOrUrl}
                  onChange={(e) => setHandleOrUrl(e.target.value)}
                  placeholder="@suamarca (opcional)"
                  className="w-full px-4 py-2.5 rounded-xl border border-[#3E2B1E]/20 bg-[#FAF8F4] text-sm focus:outline-none focus:border-[#8A6832]"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-bold uppercase tracking-wider text-[#56463A]">
                  E-mail (opcional)
                </label>
                <input
                  type="email"
                  value={contactEmail}
                  onChange={(e) => setContactEmail(e.target.value)}
                  placeholder="voce@empresa.com"
                  className="w-full px-4 py-2.5 rounded-xl border border-[#3E2B1E]/20 bg-[#FAF8F4] text-sm focus:outline-none focus:border-[#8A6832]"
                />
              </div>
            </div>

            {error && (
              <p className="text-xs font-medium text-red-700 bg-red-50 border border-red-200 rounded-xl px-4 py-2.5">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3.5 px-6 rounded-xl bg-[#111113] hover:bg-[#261810] text-[#FAF8F4] text-sm font-bold inline-flex items-center justify-center gap-2 transition-colors disabled:opacity-60 cursor-pointer"
            >
              {loading ? "Analisando sinais do seu mercado..." : "Gerar meu Raio-X de Mercado grátis"}
              <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
            </button>
          </form>
        </section>

        {/* Resultado do Diagnóstico */}
        {result && (
          <section className="space-y-6 animate-fadeIn">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#3E2B1E]/15 pb-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-widest text-[#8A6832]">
                  Diagnóstico Inicial Pronto
                </p>
                <h2 className="font-abhaya text-3xl font-bold text-[#090909]">
                  {result.diagnostic.business_name} · {result.diagnostic.segment}
                </h2>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={handleCopyShareLink}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-[#3E2B1E]/20 bg-white hover:border-[#8A6832] text-xs font-semibold cursor-pointer"
                >
                  {copiedLink ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-[#8A6832]" />}
                  {copiedLink ? "Link copiado!" : "Copiar link compartilhável"}
                </button>
                <Link
                  href={result.share_path}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#C7A96F]/20 text-[#261810] text-xs font-semibold hover:bg-[#C7A96F]/30"
                >
                  <Share2 className="w-3.5 h-3.5 text-[#8A6832]" />
                  Abrir página pública
                </Link>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {/* Card 1: Posicionamento */}
              <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                  <Compass className="w-4 h-4" />
                  1. Oportunidade de Posicionamento
                </div>
                <h3 className="text-lg font-bold">{result.diagnostic.positioning_opportunity.title}</h3>
                <p className="text-sm text-[#56463A] leading-relaxed">
                  {result.diagnostic.positioning_opportunity.summary}
                </p>
                <div className="pt-2 space-y-1">
                  <p className="text-[11px] font-bold uppercase text-[#6E5D4F]">
                    Promessas saturadas para evitar:
                  </p>
                  <ul className="space-y-1 text-xs text-[#56463A] list-disc pl-4">
                    {result.diagnostic.positioning_opportunity.saturated_promises_to_avoid.map((item, i) => (
                      <li key={i}>{item}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Card 2: Top 3 Dores */}
              <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                  <MessageSquareWarning className="w-4 h-4" />
                  2. Principais Dores e Objeções da Audiência
                </div>
                <div className="space-y-3">
                  {result.diagnostic.top_audience_pains.map((p) => (
                    <div key={p.rank} className="p-3 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/10">
                      <p className="text-sm font-semibold text-[#090909]">
                        #{p.rank} · {p.pain}
                      </p>
                      <p className="text-xs text-[#56463A] mt-1">{p.commercial_impact}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Card 3: Ponto Cego Competitivo */}
              <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                  <Eye className="w-4 h-4" />
                  3. Ponto Cego dos Concorrentes
                </div>
                <h3 className="text-lg font-bold">{result.diagnostic.competitor_blindspot.title}</h3>
                <p className="text-sm text-[#56463A] leading-relaxed">
                  {result.diagnostic.competitor_blindspot.summary}
                </p>
                <p className="text-xs font-medium text-[#8A6832] bg-[#C7A96F]/10 border border-[#C7A96F]/30 rounded-xl p-3">
                  {result.diagnostic.competitor_blindspot.strategic_warning}
                </p>
              </div>

              {/* Card 4: Pauta Comercial Pronta */}
              <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                  <Target className="w-4 h-4" />
                  4. Pauta Comercial para Testar Esta Semana
                </div>
                <h3 className="text-lg font-bold">{result.diagnostic.weekly_commercial_angle.title}</h3>
                <p className="text-sm italic text-[#261810] bg-[#FAF8F4] p-3 rounded-xl border border-[#3E2B1E]/10">
                  “{result.diagnostic.weekly_commercial_angle.hook}”
                </p>
                <ol className="space-y-1.5 text-xs text-[#56463A] list-decimal pl-4">
                  {result.diagnostic.weekly_commercial_angle.structure.map((s, idx) => (
                    <li key={idx}>{s}</li>
                  ))}
                </ol>
              </div>
            </div>

            {/* Nota de Transparência + CTA de Conversão */}
            <div className="rounded-3xl bg-[#111113] text-[#FAF8F4] p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
              <div className="space-y-2 max-w-xl">
                <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#C7A96F] uppercase tracking-wider">
                  <ShieldCheck className="w-4 h-4" />
                  Quer o diagnóstico completo com evidências dos seus concorrentes?
                </div>
                <p className="text-sm text-[#FAF8F4]/80 leading-relaxed">
                  {result.diagnostic.sample_transparency.note}
                </p>
              </div>
              <Link
                href={`/trial?plan=growth${refCode ? `&ref=${encodeURIComponent(refCode)}` : ""}`}
                className="shrink-0 px-6 py-3.5 rounded-xl bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] text-[#090909] text-xs font-bold inline-flex items-center gap-2 hover:opacity-95"
              >
                Desbloquear plataforma completa
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default function MarketXRayPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-[#FAF8F4] flex items-center justify-center text-sm text-[#56463A]">
          Carregando Raio-X de Mercado...
        </div>
      }
    >
      <MarketXRayContent />
    </Suspense>
  );
}
