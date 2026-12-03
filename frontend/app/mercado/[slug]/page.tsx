"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  Compass,
  MessageSquareWarning,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";

interface ResearchReport {
  slug: string;
  category: string;
  title: string;
  headline: string;
  published_date: string;
  findings: {
    top_buyer_objections: string[];
    saturated_positions: string[];
    differentiation_angles: string[];
  };
  lgpd_benchmark: {
    k_anonymity_met: boolean;
    k_anonymity_threshold: number;
    commercial_conversion?: {
      suppressed_for_k_anonymity: boolean;
      whatsapp_to_conversation_pct?: number | null;
      conversation_to_sale_pct?: number | null;
      note?: string;
    };
    transparency_note?: string;
  };
  cta: {
    label: string;
    href: string;
  };
}

export default function PublicSegmentResearchPage() {
  const params = useParams();
  const slug = String(params?.slug || "");
  const [report, setReport] = useState<ResearchReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    if (!slug) return;
    fetch(`${API_URL}/api/public/research/segments/${encodeURIComponent(slug)}`)
      .then(async (res) => {
        if (!res.ok) throw new Error("Estudo não encontrado.");
        return res.json();
      })
      .then((data: ResearchReport) => setReport(data))
      .catch((err) => setError(err?.message || "Erro ao carregar estudo."))
      .finally(() => setLoading(false));
  }, [API_URL, slug]);

  if (loading) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] flex items-center justify-center text-sm text-[#56463A]">
        Carregando estudo de mercado...
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] flex flex-col items-center justify-center gap-4 px-6 text-center">
        <h1 className="font-abhaya text-3xl font-bold">Estudo indisponível</h1>
        <p className="text-sm text-[#56463A]">{error}</p>
        <Link
          href="/mercado"
          className="px-5 py-2.5 rounded-xl bg-[#111113] text-[#FAF8F4] text-xs font-bold"
        >
          Ver todos os estudos
        </Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-[#090909] font-montserrat">
      <header className="border-b border-[#3E2B1E]/12 bg-white/90 backdrop-blur-md">
        <div className="max-w-4xl mx-auto px-5 h-16 flex items-center justify-between">
          <Link
            href="/mercado"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#56463A] hover:text-[#090909]"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Marco Zero Research
          </Link>
          <Link
            href="/raio-x"
            className="px-4 py-2 rounded-full bg-[#111113] text-[#FAF8F4] text-xs font-semibold inline-flex items-center gap-1.5"
          >
            Raio-X grátis
            <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
          </Link>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-5 py-10 space-y-8">
        <header className="space-y-3 border-b border-[#3E2B1E]/12 pb-6">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#C7A96F]/15 text-[#8A6832] text-[11px] font-bold uppercase tracking-wider">
            {report.category} · Atualizado em {report.published_date}
          </span>
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold leading-tight">
            {report.headline}
          </h1>
          <p className="text-sm text-[#56463A]">
            Estudo aberto sobre <strong>{report.title}</strong> — padrões observados no mercado
            brasileiro com proteção estrita de privacidade (LGPD).
          </p>
        </header>

        <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
              <MessageSquareWarning className="w-4 h-4" />
              Objeções Recorrentes do Comprador
            </div>
            <ul className="space-y-2.5 text-sm text-[#261810]">
              {report.findings.top_buyer_objections.map((obj, idx) => (
                <li key={idx} className="p-3 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/10">
                  {obj}
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
              <Compass className="w-4 h-4" />
              Posicionamentos Saturados no Segmento
            </div>
            <ul className="space-y-2.5 text-sm text-[#56463A] list-disc pl-5">
              {report.findings.saturated_positions.map((pos, idx) => (
                <li key={idx}>{pos}</li>
              ))}
            </ul>

            <div className="pt-4 border-t border-[#3E2B1E]/10 space-y-2">
              <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-emerald-700">
                <TrendingUp className="w-4 h-4" />
                Ângulos de Diferenciação
              </div>
              <ul className="space-y-1.5 text-xs text-[#261810] list-disc pl-4">
                {report.findings.differentiation_angles.map((ang, idx) => (
                  <li key={idx}>{ang}</li>
                ))}
              </ul>
            </div>
          </div>
        </section>

        {/* Bloco LGPD k-anonimato */}
        <section className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-2">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
            <ShieldCheck className="w-4 h-4" />
            Benchmark Comercial Agregado (LGPD · k ≥ {report.lgpd_benchmark.k_anonymity_threshold})
          </div>
          {report.lgpd_benchmark.k_anonymity_met &&
          report.lgpd_benchmark.commercial_conversion &&
          !report.lgpd_benchmark.commercial_conversion.suppressed_for_k_anonymity ? (
            <div className="grid grid-cols-2 gap-4 pt-2">
              <div className="p-3 rounded-xl bg-[#FAF8F4]">
                <p className="text-[11px] uppercase text-[#56463A]">Clique WhatsApp → Conversa</p>
                <p className="text-2xl font-bold text-[#090909]">
                  {report.lgpd_benchmark.commercial_conversion.whatsapp_to_conversation_pct ?? "—"}%
                </p>
              </div>
              <div className="p-3 rounded-xl bg-[#FAF8F4]">
                <p className="text-[11px] uppercase text-[#56463A]">Conversa → Venda</p>
                <p className="text-2xl font-bold text-[#090909]">
                  {report.lgpd_benchmark.commercial_conversion.conversation_to_sale_pct ?? "—"}%
                </p>
              </div>
            </div>
          ) : (
            <p className="text-xs text-[#56463A] leading-relaxed">
              {report.lgpd_benchmark.commercial_conversion?.note ||
                report.lgpd_benchmark.transparency_note}
            </p>
          )}
        </section>

        <section className="rounded-3xl bg-[#111113] text-[#FAF8F4] p-7 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-5">
          <div className="space-y-1">
            <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-widest text-[#C7A96F]">
              <Sparkles className="w-3.5 h-3.5" />
              Aplique isso à sua empresa agora
            </span>
            <p className="text-sm text-[#FAF8F4]/85">
              Veja como sua marca se posiciona frente aos concorrentes no seu mercado local.
            </p>
          </div>
          <Link
            href={report.cta.href}
            className="shrink-0 px-5 py-3 rounded-xl bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] text-[#090909] text-xs font-bold inline-flex items-center gap-2"
          >
            {report.cta.label}
            <ArrowRight className="w-4 h-4" />
          </Link>
        </section>
      </main>
    </div>
  );
}
