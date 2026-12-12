"use client";

import React, { Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowLeft, ArrowRight, ShieldCheck } from "lucide-react";
import { InlineMarketXRay } from "@/components/landing/InlineMarketXRay";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";

function MarketXRayContent() {
  const searchParams = useSearchParams();
  const refCode = searchParams.get("ref") || "";

  return (
    <div className="min-h-screen bg-[#F3EFE6] text-[#261810] font-montserrat selection:bg-[#C7A96F] selection:text-[#090909]">
      {/* Header Soberano */}
      <header className="border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/92 backdrop-blur-md sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-5 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <Link
              href="/"
              className="font-abhaya text-2xl font-bold tracking-tight text-[#090909]"
            >
              marco zero.
            </Link>
            <Link
              href="/"
              className="hidden sm:inline-flex items-center gap-1.5 text-xs font-medium text-[#6E5D4F] hover:text-[#090909] transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              Ler a carta completa
            </Link>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href="/login"
              className="text-xs font-semibold text-[#56463A] hover:text-[#090909] px-3 py-2"
            >
              Entrar
            </Link>
            <Link
              href={`/trial?plan=growth${refCode ? `&ref=${encodeURIComponent(refCode)}` : ""}`}
              className="px-4 py-2 rounded-full bg-[#111113] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 hover:bg-[#261810] transition-colors"
            >
              Testar 7 dias sem cartão
              <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-5 py-12 sm:py-16 space-y-10">
        {/* Hero Executivo do Raio-X */}
        <section className="text-center max-w-3xl mx-auto space-y-4">
          <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-[#111113] text-[#C7A96F] border border-[#C7A96F]/45 font-mono text-[10px] font-bold uppercase tracking-[0.18em]">
            RAIO-X DE MERCADO · PROVA DIRETA ANTES DE QUALQUER COMPROMISSO
          </span>
          <h1 className="font-abhaya text-4xl sm:text-5xl lg:text-6xl font-bold leading-[1.06] text-[#090909]">
            Descubra em 30 segundos o que o seu mercado demanda — e onde seus concorrentes estão{" "}
            <span className="text-[#8A6832]">cegos.</span>
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed max-w-2xl mx-auto">
            100% gratuito e sem cartão. Informe seu segmento, receba o{" "}
            <strong>Estudo Raio-X completo na tela e em PDF no seu e-mail</strong>: tese de
            Oceano Azul + Matriz ERRC, as 3 objeções ocultas do comprador, roteiro palavra por
            palavra do Swipe File, script de WhatsApp e plano de 72 horas.
          </p>
        </section>

        {/* Terminal Interativo Unificado */}
        <InlineMarketXRay refCode={refCode} compactHeader={true} />

        {/* Rodapé de Lastro */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
          <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1">
            <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
              01 · ZERO IMPROVISO
            </div>
            <p className="text-xs text-[#56463A] leading-relaxed">
              Na plataforma completa, o Motor PRISMA v3 minera 9 fontes públicas ao vivo e ancora
              cada tese em evidências clicáveis <code className="text-[#261810]">[E001]</code>.
            </p>
          </div>
          <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1">
            <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
              02 · {SWIPE_VERIFIED_FLOOR}+ CARTAS CLÁSSICAS
            </div>
            <p className="text-xs text-[#56463A] leading-relaxed">
              Cada pauta nasce moldada sobre o nosso Swipe File verificado — com Brand Guard
              anti-AI Slop e conformidade CFM, CFO, OAB, CRP, CFC e CONAR.
            </p>
          </div>
          <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-2.5">
            <ShieldCheck className="w-4 h-4 text-[#8A6832] shrink-0 mt-0.5" />
            <div>
              <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
                03 · TRANSPARÊNCIA TOTAL
              </div>
              <p className="text-xs text-[#56463A] leading-relaxed mt-0.5">
                Links compartilháveis em 1 clique para enviar ao seu sócio, equipe comercial ou
                cliente — sem promessas infladas.
              </p>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default function MarketXRayPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-[#F3EFE6] flex items-center justify-center text-sm text-[#56463A]">
          Carregando Raio-X de Mercado...
        </div>
      }
    >
      <MarketXRayContent />
    </Suspense>
  );
}
