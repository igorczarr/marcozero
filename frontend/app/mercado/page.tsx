"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, Compass, Sparkles } from "lucide-react";

interface SegmentItem {
  slug: string;
  title: string;
  headline: string;
  category: string;
}

export default function MarcoZeroResearchIndexPage() {
  const [segments, setSegments] = useState<SegmentItem[]>([]);
  const [loading, setLoading] = useState(true);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    fetch(`${API_URL}/api/public/research/segments`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.segments) setSegments(data.segments);
      })
      .finally(() => setLoading(false));
  }, [API_URL]);

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-[#090909] font-montserrat">
      <header className="border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/90 backdrop-blur-md sticky top-0 z-30">
        <div className="max-w-5xl mx-auto px-5 h-16 flex items-center justify-between">
          <Link href="/" className="font-abhaya text-2xl font-bold text-[#090909]">
            marco zero.
          </Link>
          <div className="flex items-center gap-3">
            <Link
              href="/raio-x"
              className="px-4 py-2 rounded-full bg-[#111113] text-[#FAF8F4] text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-[#261810]"
            >
              Raio-X de Mercado grátis
              <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-5 py-12 space-y-10">
        <section className="max-w-3xl space-y-4">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#C7A96F]/15 border border-[#C7A96F]/35 text-[11px] font-bold uppercase tracking-widest text-[#8A6832]">
            <BookOpen className="w-3.5 h-3.5" />
            Marco Zero Research · Estudos Abertos
          </span>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold leading-tight">
            O que o consumidor brasileiro está exigindo em cada segmento.
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
            Relatórios públicos e anonimizados sobre objeções recorrentes, posicionamentos
            saturados e oportunidades reais de diferenciação no Brasil.
          </p>
        </section>

        {loading ? (
          <p className="text-sm text-[#56463A]">Carregando estudos publicados...</p>
        ) : (
          <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {segments.map((seg) => (
              <Link
                key={seg.slug}
                href={`/mercado/${seg.slug}`}
                className="group rounded-2xl border border-[#3E2B1E]/15 bg-white p-6 flex flex-col justify-between gap-4 hover:border-[#8A6832] transition-all"
              >
                <div className="space-y-2">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                    {seg.category}
                  </span>
                  <h2 className="text-xl font-bold text-[#090909] group-hover:text-[#8A6832] transition-colors">
                    {seg.title}
                  </h2>
                  <p className="text-sm text-[#56463A] leading-relaxed">{seg.headline}</p>
                </div>
                <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#261810]">
                  <Compass className="w-3.5 h-3.5 text-[#8A6832]" />
                  Ler estudo completo
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
                </div>
              </Link>
            ))}
          </section>
        )}

        <section className="rounded-3xl bg-[#111113] text-[#FAF8F4] p-7 sm:p-9 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
          <div className="space-y-1.5 max-w-xl">
            <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-widest text-[#C7A96F]">
              <Sparkles className="w-3.5 h-3.5" />
              Quer o diagnóstico do seu próprio negócio?
            </span>
            <p className="text-sm text-[#FAF8F4]/85">
              Gere um Raio-X gratuito em segundos para identificar espaços abertos no seu segmento.
            </p>
          </div>
          <Link
            href="/raio-x"
            className="shrink-0 px-6 py-3 rounded-xl bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] text-[#090909] text-xs font-bold inline-flex items-center gap-2"
          >
            Fazer meu Raio-X grátis
            <ArrowRight className="w-4 h-4" />
          </Link>
        </section>
      </main>
    </div>
  );
}
