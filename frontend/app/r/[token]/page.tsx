"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowRight,
  Compass,
  Eye,
  ExternalLink,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

interface SharedReportResponse {
  share_token: string;
  report_type: string;
  title: string;
  subtitle?: string;
  payload: Record<string, any>;
  view_count: number;
  hide_platform_branding: boolean;
  agency_brand_name?: string | null;
  viral_cta?: {
    label: string;
    href: string;
    ref_code?: string | null;
  } | null;
  created_at?: string | null;
}

export default function PublicSharedReportPage() {
  const params = useParams();
  const token = String(params?.token || "");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [report, setReport] = useState<SharedReportResponse | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    if (!token) return;
    fetch(`${API_URL}/api/public/reports/${encodeURIComponent(token)}`)
      .then(async (res) => {
        if (!res.ok) {
          const data = await res.json().catch(() => ({}));
          throw new Error(data.detail || "Relatório não encontrado.");
        }
        return res.json();
      })
      .then((data: SharedReportResponse) => setReport(data))
      .catch((err) => setError(err?.message || "Erro ao carregar relatório."))
      .finally(() => setLoading(false));
  }, [API_URL, token]);

  if (loading) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] flex items-center justify-center text-sm text-[#56463A]">
        Carregando relatório estratégico...
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] flex flex-col items-center justify-center px-6 text-center space-y-4">
        <h1 className="font-abhaya text-3xl font-bold text-[#090909]">
          Relatório indisponível
        </h1>
        <p className="text-sm text-[#56463A] max-w-md">{error}</p>
        <Link
          href="/raio-x"
          className="px-6 py-3 rounded-xl bg-[#111113] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-2"
        >
          Gerar um novo Raio-X de Mercado
          <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
        </Link>
      </div>
    );
  }

  const brandHeader = report.hide_platform_branding
    ? report.agency_brand_name || "Inteligência Estratégica"
    : "marco zero.";

  const opps: any[] = Array.isArray(report.payload?.opportunities)
    ? report.payload.opportunities
    : [];
  const pains: any[] = Array.isArray(report.payload?.top_audience_pains)
    ? report.payload.top_audience_pains
    : [];

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-[#090909] font-montserrat">
      <header className="border-b border-[#3E2B1E]/12 bg-white/90 backdrop-blur-md">
        <div className="max-w-4xl mx-auto px-5 h-16 flex items-center justify-between">
          <span className="font-abhaya text-2xl font-bold text-[#090909]">
            {brandHeader}
          </span>
          <span className="inline-flex items-center gap-1.5 text-xs text-[#56463A]">
            <Eye className="w-3.5 h-3.5 text-[#8A6832]" />
            {report.view_count} {report.view_count === 1 ? "visualização" : "visualizações"}
          </span>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-5 py-10 space-y-8">
        <div className="space-y-2 border-b border-[#3E2B1E]/12 pb-6">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#C7A96F]/15 text-[#8A6832] text-[11px] font-bold uppercase tracking-wider">
            <Compass className="w-3.5 h-3.5" />
            Relatório Compartilhável · Inteligência Verificável
          </span>
          <h1 className="font-abhaya text-3xl sm:text-4xl font-bold text-[#090909]">
            {report.title}
          </h1>
          {report.subtitle && (
            <p className="text-sm text-[#56463A]">{report.subtitle}</p>
          )}
        </div>

        {/* Caso seja um Mapa de Oportunidades / Radar */}
        {opps.length > 0 && (
          <section className="space-y-4">
            <h2 className="text-xs font-bold uppercase tracking-widest text-[#8A6832]">
              Oportunidades Prioritárias Identificadas
            </h2>
            <div className="grid grid-cols-1 gap-4">
              {opps.map((o, idx) => (
                <article
                  key={idx}
                  className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="text-lg font-bold text-[#090909]">{o.title}</h3>
                    <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#8A6832]">
                      Score {o.relevance_score ?? "—"}
                    </span>
                  </div>
                  <p className="text-sm text-[#56463A] leading-relaxed">{o.summary}</p>
                  {Array.isArray(o.sources) && o.sources.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-2">
                      {o.sources.map((s: any, sIdx: number) =>
                        s?.url ? (
                          <a
                            key={sIdx}
                            href={s.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-[11px] font-medium px-2.5 py-1 rounded-full bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] hover:border-[#8A6832]"
                          >
                            {s.source || "Fonte pública"}
                            <ExternalLink className="w-3 h-3 text-[#8A6832]" />
                          </a>
                        ) : null
                      )}
                    </div>
                  )}
                </article>
              ))}
            </div>
          </section>
        )}

        {/* Caso seja um Raio-X de Mercado compartilhado */}
        {report.payload?.positioning_opportunity && (
          <section className="space-y-4">
            <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-2">
              <p className="text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                Oportunidade de Posicionamento
              </p>
              <h2 className="text-xl font-bold">
                {report.payload.positioning_opportunity.title}
              </h2>
              <p className="text-sm text-[#56463A] leading-relaxed">
                {report.payload.positioning_opportunity.summary}
              </p>
            </div>

            {pains.length > 0 && (
              <div className="rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 space-y-3">
                <p className="text-xs font-bold uppercase tracking-wider text-[#8A6832]">
                  Principais Dores da Audiência
                </p>
                {pains.map((p: any, idx: number) => (
                  <div key={idx} className="p-3 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/10">
                    <p className="text-sm font-semibold">{p.pain}</p>
                    <p className="text-xs text-[#56463A] mt-1">{p.commercial_impact}</p>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}

        {/* Nota de Transparência */}
        {report.payload?.sample_transparency?.note && (
          <div className="rounded-2xl border border-[#3E2B1E]/12 bg-white/70 p-4 flex items-start gap-3 text-xs text-[#56463A]">
            <ShieldCheck className="w-4 h-4 text-[#8A6832] shrink-0 mt-0.5" />
            <p>{report.payload.sample_transparency.note}</p>
          </div>
        )}

        {/* Rodapé Viral PLG (exibido quando não White-Label) */}
        {report.viral_cta && (
          <section className="rounded-3xl bg-[#111113] text-[#FAF8F4] p-6 sm:p-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-5">
            <div className="space-y-1">
              <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-widest text-[#C7A96F]">
                <Sparkles className="w-3.5 h-3.5" />
                Gerado com inteligência Marco Zero
              </span>
              <p className="text-sm text-[#FAF8F4]/85">
                Descubra oportunidades pouco exploradas e objeções reais do seu segmento em segundos.
              </p>
            </div>
            <Link
              href={report.viral_cta.href}
              className="shrink-0 px-5 py-3 rounded-xl bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] text-[#090909] text-xs font-bold inline-flex items-center gap-2 hover:opacity-95"
            >
              {report.viral_cta.label}
              <ArrowRight className="w-4 h-4" />
            </Link>
          </section>
        )}
      </main>
    </div>
  );
}
