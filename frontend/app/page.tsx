"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence, Variants } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Copy,
  FileSearch,
  Lock,
  Minus,
  Radar,
  ShieldCheck,
  Sliders,
  UserSearch,
  X,
} from "lucide-react";
import { XRayDemoCard } from "@/components/landing/XRayDemoCard";
import { AntigravityAmbientCanvas } from "@/components/landing/AntigravityAmbientCanvas";
import { RealTimeViewsSimulator } from "@/components/landing/RealTimeViewsSimulator";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";

const logoPathVariants: Variants = {
  hidden: { pathLength: 0, strokeOpacity: 0 },
  visible: {
    pathLength: 1,
    strokeOpacity: 1,
    transition: {
      pathLength: { duration: 1.25, ease: "easeInOut" },
      strokeOpacity: { duration: 0.25, ease: "easeOut" },
    },
  },
};

const MarcoZeroMark = ({
  className = "w-6 h-6",
  animated = false,
  strokeColor = "#8A6832",
}: {
  className?: string;
  animated?: boolean;
  strokeColor?: string;
}) => (
  <svg
    viewBox="340 360 380 380"
    className={`overflow-visible ${className}`}
    aria-hidden="true"
  >
    <g fill="none">
      {animated ? (
        <>
          <motion.path
            variants={logoPathVariants}
            initial="hidden"
            animate="visible"
            stroke={strokeColor}
            strokeWidth="15"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="drop-shadow-[0_0_16px_rgba(199,169,111,0.5)]"
            d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
          />
          <motion.polygon
            variants={logoPathVariants}
            initial="hidden"
            animate="visible"
            stroke={strokeColor}
            strokeWidth="15"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="drop-shadow-[0_0_16px_rgba(199,169,111,0.5)]"
            points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
          />
        </>
      ) : (
        <>
          <path
            stroke={strokeColor}
            strokeWidth="16"
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
          />
          <polygon
            stroke={strokeColor}
            strokeWidth="16"
            strokeLinecap="round"
            strokeLinejoin="round"
            points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
          />
        </>
      )}
    </g>
  </svg>
);

const MOVEMENT_LADDER = [
  {
    step: "01",
    name: "Desconhecido",
    subtitle: "Atenção nos primeiros 4 segundos",
    detail:
      "Ele para de rolar o feed porque sua abertura descreve uma situação que ele viveu recentemente — baseada nas dúvidas e comentários reais do seu público.",
  },
  {
    step: "02",
    name: "Interessado",
    subtitle: "Clareza sobre o problema",
    detail:
      "Você explica de forma simples o que está travando o resultado dele e por que o jeito comum de tentar resolver não funciona.",
  },
  {
    step: "03",
    name: "Convencido",
    subtitle: "Moldagem pelo Swipe File",
    detail:
      "Uma estrutura clássica do Swipe File moldada com o seu tom de voz, seus casos e seu método gera uma confiança que textos genéricos não conseguem.",
  },
  {
    step: "04",
    name: "Cliente",
    subtitle: "Conversa sem pedido de desconto",
    detail:
      "Com as principais dúvidas respondidas no próprio conteúdo, ele chama no Direct ou WhatsApp perguntando como contratar.",
  },
  {
    step: "05",
    name: "Indicador",
    subtitle: "Crescimento contínuo",
    detail:
      "Cada cliente atendido gera novas provas e resultados que fortalecem seus próximos conteúdos.",
  },
];

const COMPARISON_ROWS = [
  {
    feature: "Estudo de Público com dados reais (Amazon, YouTube, Reddit, Reclame Aqui e buscas no Google)",
    mz: true,
    gpt: false,
    agency: "Opiniões sem pesquisa",
  },
  {
    feature: `Mais de ${SWIPE_VERIFIED_FLOOR} modelos no Swipe File com moldagem guiada para o seu negócio`,
    mz: true,
    gpt: "Textos padronizados",
    agency: "Fórmulas repetidas",
  },
  {
    feature: "Conecta Público, Posicionamento, Linha Editorial, Mercado e Roteiro para o seu negócio",
    mz: true,
    gpt: false,
    agency: false,
  },
  {
    feature: "Orientações práticas que mostram como estruturar e gravar cada conteúdo",
    mz: true,
    gpt: false,
    agency: false,
  },
  {
    feature: "Radar de Mercado diário (Buscas em alta, Notícias 24h, YouTube e Artigos científicos)",
    mz: true,
    gpt: false,
    agency: "Manual e lento",
  },
  {
    feature: "Investimento mensal para transformar sinais de mercado em decisões comerciais",
    mz: "A partir de R$ 49/mês (SaaS)",
    gpt: "R$ 115/mês + horas de pesquisa manual",
    agency: "R$ 2.500 – R$ 6.000/mês",
  },
];

const PLANS = [
  {
    id: "pro",
    legacyId: "pro",
    name: "Pro · Entrada",
    tagline:
      "Para profissionais e pequenos negócios transformarem sinais reais de mercado em posicionamento claro e plano mensal.",
    monthly: 49,
    annualTotal: 490,
    annualMonthly: 40.83,
    annualOnly: false,
    featured: false,
    badge: "Software Self-Service",
    cta: "Começar no Pro · R$ 49/mês",
    items: [
      "1 workspace com Memória Estratégica do seu negócio",
      "Central de Decisões com 3 oportunidades acionáveis por ciclo",
      "Diagnóstico de público e posicionamento baseado em evidências reais",
      "Radar de Mercado semanal com fontes verificáveis",
      "Estúdio guiado com 20 estruturas clássicas essenciais",
    ],
  },
  {
    id: "growth",
    legacyId: "growth",
    name: "Crescimento · Especialista",
    tagline:
      "Inteligência de mercado contínua, atribuição de conversas no WhatsApp e acesso integral ao acervo verificado.",
    monthly: 147,
    annualTotal: 1470,
    annualMonthly: 122.5,
    annualOnly: false,
    featured: true,
    badge: "Mais Recomendado · SaaS Completo",
    cta: "Assinar Crescimento · R$ 147/mês",
    items: [
      "Até 2 workspaces com atualização mensal contínua de mercado",
      "Radar Vivo diário 24h com alertas de oportunidades pouco exploradas",
      `Acesso integral ao acervo verificado com mais de ${SWIPE_VERIFIED_FLOOR} estruturas`,
      "Links rastreáveis de WhatsApp e acompanhamento de resultado comercial",
      "Guardião de Marca e conformidade (CFM, CFO, OAB, CRP, CFC, CONAR)",
    ],
  },
  {
    id: "partner",
    legacyId: "partner",
    name: "Partner · Agências",
    tagline:
      "Para agências e consultorias que gerenciam carteiras de clientes com portal de aprovação e entregas White-Label.",
    monthly: 297,
    annualTotal: 2970,
    annualMonthly: 247.5,
    annualOnly: false,
    featured: false,
    badge: "3 Marcas Inclusas · +R$ 59/marca",
    cta: "Contratar Partner · R$ 297/mês",
    items: [
      "3 workspaces de clientes inclusos (+ R$ 59/mês por marca adicional, até 15)",
      "Portal de Aprovação e Colaboração por link sem senha para clientes",
      "Exportação White-Label de diagnósticos e planos com a sua marca",
      `Acervo completo (${SWIPE_VERIFIED_FLOOR} estruturas) + benchmarks por nicho`,
      "Programa de Parceiros com indicação rastreável e segurança 2FA",
    ],
  },
  {
    id: "consultoria_avulsa",
    legacyId: "consultoria_anual",
    name: "Consultoria Estratégica Avulsa",
    tagline:
      "Serviço high-ticket independente do software: 4 Dossiês completos em PDF, apresentação em slides e reunião individual.",
    monthly: 1000,
    annualTotal: 1000,
    annualMonthly: 1000,
    annualOnly: true,
    featured: false,
    badge: "Serviço Avulso · Pagamento Único",
    cta: "Contratar Consultoria · R$ 1.000",
    items: [
      "Pagamento único de R$ 1.000 — desacoplado de assinatura recorrente",
      "Reunião individual de alinhamento estratégico com consultor sênior",
      "Apresentação executiva dos estudos em slides interativos",
      "4 Dossiês curados em PDF: Público, Posicionamento, Linha Editorial e Mensagem",
      "Ideal para estruturar sua tese comercial antes de escalar no software",
    ],
  },
];

const PAGE_50_50_TEMPLATE = `[BLOCO 1 · ABERTURA (2 LINHAS)]
Dois [PROFISSIONAIS DO SEU SEGMENTO]. O mesmo [PONTO DE PARTIDA / DEDICAÇÃO].
Resultados opostos em [RESULTADO QUE SEU CLIENTE PROCURA].

[BLOCO 2 · O PROBLEMA REAL DO DIA A DIA]
Eles conhecem a mesma técnica e trabalham todos os dias. Mas, quando [SITUAÇÃO REAL DO SEU CLIENTE], um conquista [RESULTADO CONCRETO] com constância. O outro continua travado em [PROBLEMA RECORRENTE DO SEU PÚBLICO]. O que diferenciou os dois não foi esforço — foi [PONTO CENTRAL DO SEU MÉTODO].

[BLOCO 3 · POR QUE AS SOLUÇÕES COMUNS FALHAM]
Não foi [ERRO COMUM 1 DO SEU MERCADO]. Não foi [ERRO COMUM 2]. Nem [SOLUÇÃO RÁPIDA DA MODA]. O resultado vem para quem corrige [O QUE O SEU SERVIÇO RESOLVE].

[BLOCO 4 · CHAMADA PARA AÇÃO]
Conheça [SEU SERVIÇO / SEU MÉTODO] e veja como aplicar na prática.`;

export default function MarcoZeroLandingPage() {
  const [isPreloading, setIsPreloading] = useState(true);
  const [billingCycle, setBillingCycle] = useState<"monthly" | "annual">("monthly");
  const [focusedPlanIndex, setFocusedPlanIndex] = useState<number>(1); // R$ 29/mês centralizado por padrão
  const [transformedCount, setTransformedCount] = useState<number>(501);
  const [activeSection, setActiveSection] = useState<string>("");
  const [scrollProgress, setScrollProgress] = useState<number>(0);
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);
  const [showPageXRay, setShowPageXRay] = useState(false);
  const [copiedPageModel, setCopiedPageModel] = useState(false);
  const [checkoutUrls, setCheckoutUrls] = useState<
    Record<string, { monthly?: string | null; annual?: string | null }>
  >({});

  const handleStepPlan = (dir: -1 | 1) => {
    setFocusedPlanIndex((prev) => (prev + dir + PLANS.length) % PLANS.length);
  };

  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", "sovereign");
    }
    const timer = setTimeout(() => {
      setIsPreloading(false);
    }, 1350);

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    fetch(`${apiUrl}/api/billing/plans`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data) return;
        const liveCount =
          typeof data.transformed_count === "number"
            ? data.transformed_count
            : data.sales_count;
        if (typeof liveCount === "number" && liveCount >= 501) {
          setTransformedCount(liveCount);
        }
        if (!data.plans) return;
        const map: Record<string, { monthly?: string | null; annual?: string | null }> = {};
        for (const p of data.plans) {
          if (p?.id && p?.checkout_urls) {
            map[p.id] = p.checkout_urls;
          }
        }
        setCheckoutUrls(map);
      })
      .catch(() => {});

    return () => clearTimeout(timer);
  }, []);

  // Scroll-Spy preciso seção por seção + barra de progresso editorial
  useEffect(() => {
    const sectionIds = ["assimetria", "maquina", "moldagem", "planos"];

    const updateActiveSection = () => {
      const scrollY = window.scrollY;
      const docHeight =
        document.documentElement.scrollHeight - document.documentElement.clientHeight;
      setScrollProgress(docHeight > 0 ? Math.min(100, (scrollY / docHeight) * 100) : 0);

      if (scrollY < 260) {
        setActiveSection("");
        return;
      }

      const probeY = scrollY + 180;
      let current = "";
      for (const id of sectionIds) {
        const el = document.getElementById(id);
        if (el && el.offsetTop <= probeY) {
          current = id;
        }
      }
      setActiveSection(current);
    };

    updateActiveSection();
    window.addEventListener("scroll", updateActiveSection, { passive: true });
    window.addEventListener("resize", updateActiveSection);
    return () => {
      window.removeEventListener("scroll", updateActiveSection);
      window.removeEventListener("resize", updateActiveSection);
    };
  }, []);

  const handleCopyPageModel = () => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(PAGE_50_50_TEMPLATE);
      setCopiedPageModel(true);
      setTimeout(() => setCopiedPageModel(false), 2200);
    }
  };

  return (
    <div className="relative min-h-screen w-full bg-[#F3EFE6] text-[#261810] font-montserrat selection:bg-[#C7A96F] selection:text-[#090909] overflow-x-hidden">
      {/* =====================================================================
          0. PRELOADER OFICIAL COM ANIMAÇÃO VETORIAL DA NOSSA LOGO
          ===================================================================== */}
      <AnimatePresence>
        {isPreloading && (
          <motion.div
            key="mz-logo-preloader"
            initial={{ opacity: 1 }}
            exit={{ opacity: 0, transition: { duration: 0.45, ease: "easeInOut" } }}
            onClick={() => setIsPreloading(false)}
            className="fixed inset-0 z-50 bg-[#0A0A0C] text-[#FAF8F4] flex flex-col items-center justify-center p-6 cursor-pointer"
          >
            <div className="relative flex flex-col items-center space-y-6">
              <div className="relative w-24 h-24 sm:w-28 sm:h-28 flex items-center justify-center">
                <div className="absolute inset-0 rounded-full bg-[#C7A96F]/15 blur-2xl animate-pulse" />
                <MarcoZeroMark
                  className="w-20 h-20 sm:w-24 sm:h-24"
                  animated={true}
                  strokeColor="#C7A96F"
                />
              </div>
              <div className="text-center space-y-1.5">
                <div className="font-abhaya text-3xl sm:text-4xl font-bold tracking-tight text-[#FAF8F4]">
                  marco zero.
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* =====================================================================
          0.5. CAMPO INTERATIVO VIVO ESTILO GOOGLE ANTIGRAVITY (60FPS CANVAS)
          ===================================================================== */}
      <AntigravityAmbientCanvas />

      {/* =====================================================================
          1. HEADER FIXO NO DESKTOP (lg+) + BOTTOM PILL FLUTUANTE NO MOBILE (<lg)
          ===================================================================== */}
      <header className="hidden lg:block fixed top-0 left-0 right-0 z-40 w-full backdrop-blur-xl bg-[#F3EFE6]/88 border-b border-[#3E2B1E]/10">
        <div className="mz-shell h-16 flex items-center justify-between gap-4">
          <Link href="/" className="flex items-center gap-2.5 group shrink-0">
            <MarcoZeroMark className="w-6 h-6 transition-transform duration-300 group-hover:scale-105" />
            <span className="font-abhaya text-2xl font-bold tracking-tight text-[#090909]">
              marco zero.
            </span>
          </Link>

          <nav
            aria-label="Navegação principal"
            className="flex items-center gap-1 p-1 rounded-full bg-[#FAF8F4]/92 border border-[#3E2B1E]/12 shadow-[0_4px_20px_-8px_rgba(10,10,12,0.1)] text-xs font-medium text-[#56463A]"
          >
            {(
              [
                { id: "assimetria", label: "Por que funciona" },
                { id: "maquina", label: "Como funciona" },
                { id: "moldagem", label: "Moldagem & Swipe File" },
                { id: "planos", label: "Planos" },
              ] as const
            ).map((item) => {
              const isActive = activeSection === item.id;
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  aria-current={isActive ? "location" : undefined}
                  className={`px-3.5 py-1.5 rounded-full inline-flex items-center gap-1.5 transition-all ${
                    isActive
                      ? "bg-[#111113] text-[#C7A96F] font-bold shadow-sm"
                      : "hover:bg-[#261810]/8 hover:text-[#090909]"
                  }`}
                >
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-[#C7A96F] shrink-0" />
                  )}
                  {item.label}
                </a>
              );
            })}
            <Link
              href="/seguranca"
              className="px-3.5 py-1.5 rounded-full hover:bg-[#261810]/8 hover:text-[#090909] transition-all"
            >
              Segurança
            </Link>
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            <Link
              href="/login"
              className="px-4 py-2 rounded-full text-xs font-semibold text-[#261810] hover:bg-[#3E2B1E]/8 transition-colors"
            >
              Entrar
            </Link>
            <Link
              href="/trial"
              className="mz-btn-primary px-4 sm:px-5 py-2 text-xs font-semibold inline-flex items-center gap-1.5"
            >
              Testar 7 dias
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {/* Linha editorial de progresso da leitura */}
        <div className="h-[2px] w-full bg-[#3E2B1E]/6 overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-[#8A6832] to-[#C7A96F] transition-[width] duration-150 ease-out"
            style={{ width: `${scrollProgress}%` }}
          />
        </div>
      </header>

      {/* Assinatura limpa no topo mobile (não fixa) */}
      <div className="relative z-10 flex lg:hidden items-center justify-center pt-5 pb-1">
        <Link href="/" className="flex items-center gap-2">
          <MarcoZeroMark className="w-5 h-5" />
          <span className="font-abhaya text-xl font-bold tracking-tight text-[#090909]">
            marco zero.
          </span>
        </Link>
      </div>

      {/* Bottom Pill Flutuante no Mobile (< lg) com Scroll-Spy */}
      <nav
        aria-label="Navegação mobile"
        className="lg:hidden fixed bottom-4 left-1/2 -translate-x-1/2 z-40 w-[calc(100%-1.5rem)] max-w-md rounded-full backdrop-blur-2xl bg-[#111113]/92 text-[#FAF8F4] border border-[#C7A96F]/40 shadow-[0_20px_50px_-12px_rgba(10,10,12,0.55)] p-1.5 flex items-center justify-between gap-1"
      >
        <Link
          href="/"
          aria-label="Início Marco Zero"
          className="w-9 h-9 rounded-full bg-[#1C1C20] border border-[#C7A96F]/30 flex items-center justify-center shrink-0"
        >
          <MarcoZeroMark className="w-4 h-4" strokeColor="#C7A96F" />
        </Link>

        <div className="flex items-center gap-0.5 overflow-x-auto no-scrollbar px-1 text-[11px] font-medium text-[#FAF8F4]/80">
          {(
            [
              { id: "assimetria", label: "Por que" },
              { id: "maquina", label: "Como" },
              { id: "moldagem", label: "Exemplos" },
              { id: "planos", label: "Planos" },
            ] as const
          ).map((item) => {
            const isActive = activeSection === item.id;
            return (
              <a
                key={item.id}
                href={`#${item.id}`}
                aria-current={isActive ? "location" : undefined}
                className={`px-2.5 py-1.5 rounded-full whitespace-nowrap transition-all ${
                  isActive
                    ? "bg-[#C7A96F]/22 text-[#C7A96F] font-bold"
                    : "hover:bg-[#FAF8F4]/10 hover:text-[#FAF8F4]"
                }`}
              >
                {item.label}
              </a>
            );
          })}
          <Link
            href="/login"
            className="px-2.5 py-1.5 rounded-full hover:bg-[#FAF8F4]/10 hover:text-[#FAF8F4] whitespace-nowrap transition-colors"
          >
            Entrar
          </Link>
        </div>

        <Link
          href="/trial"
          className="shrink-0 px-3.5 py-2 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-[11px] font-bold inline-flex items-center gap-1 transition-all"
        >
          Testar 7d
          <ArrowRight className="w-3 h-3" />
        </Link>
      </nav>

      <main className="relative z-10 lg:pt-16">
        {/* ===================================================================
            2. HERO — HEADLINE CLARA E DIRETA
            =================================================================== */}
        <section className="relative overflow-hidden border-b border-[#3E2B1E]/12">
          <div className="relative mz-shell pt-12 sm:pt-18 pb-16 sm:pb-24">
            <div className="flex items-center justify-center mb-7">
              <button
                type="button"
                onClick={() => setShowPageXRay(true)}
                className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-[#FFFFFF]/90 hover:bg-[#FFFFFF] border border-[#8A6832]/35 font-mono text-[10px] sm:text-[11px] font-bold text-[#261810] shadow-sm transition-all cursor-pointer"
              >
                <Copy className="w-3.5 h-3.5 text-[#8A6832]" />
                Ver estrutura desta página
              </button>
            </div>

            {/* HEADLINE EM DUAS LINHAS — POSICIONAMENTO P0.4 */}
            <div className="max-w-[1280px] mx-auto text-center space-y-6">
              <h1 className="font-abhaya text-[26px] sm:text-[42px] md:text-[50px] lg:text-[58px] xl:text-[64px] font-bold text-[#090909] leading-[1.06] tracking-[-0.028em]">
                <span className="block sm:whitespace-nowrap">
                  Seu negócio não precisa de mais conteúdo.
                </span>
                <span className="block text-[#8A6832] sm:whitespace-nowrap">
                  Precisa saber o que dizer, para quem e por quê.
                </span>
              </h1>

              <p className="text-base sm:text-lg text-[#56463A] max-w-2xl mx-auto leading-relaxed font-normal">
                O Marco Zero transforma sinais reais de mercado em decisões estratégicas,
                posicionamento diferenciado e execução comercial.{" "}
                <strong className="text-[#090909] font-semibold">
                  Entenda o que seu mercado está demandando, o que seus concorrentes ignoram e qual
                  mensagem gera clientes de verdade.
                </strong>
              </p>

              <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3.5">
                <Link
                  href="/raio-x"
                  className="mz-btn-primary w-full sm:w-auto px-8 py-4 text-sm font-semibold inline-flex items-center justify-center gap-2"
                >
                  Gerar meu Raio-X de Mercado grátis
                  <ArrowRight className="w-4 h-4" />
                </Link>
                <a
                  href="#planos"
                  className="mz-btn-secondary w-full sm:w-auto px-7 py-4 text-sm font-semibold inline-flex items-center justify-center gap-2 bg-[#FFFFFF]/90"
                >
                  <FileSearch className="w-4 h-4 text-[#8A6832]" />
                  Ver planos para empresas e agências
                </a>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            3. POR QUE FUNCIONA — CLAREZA E AUTENTICIDADE EM VEZ DE TEXTOS GENÉRICOS
            =================================================================== */}
        <section
          id="assimetria"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/90"
        >
          <div className="mz-shell">
            <div className="grid grid-cols-1 2xl:grid-cols-12 gap-8 2xl:gap-12 items-start">
              <div className="2xl:col-span-4 max-w-3xl 2xl:max-w-none mx-auto text-center 2xl:text-left space-y-3 2xl:sticky 2xl:top-24">
                <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#8A6832] font-bold">
                  COMUNICAÇÃO CLARA E AUTORAL
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl 2xl:text-4xl min-[1920px]:text-5xl font-bold text-[#090909] leading-tight">
                  O mercado não premia quem fala difícil. Premia quem entende o cliente.
                </h2>
                <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
                  Quando milhares de profissionais pedem textos para a mesma inteligência
                  artificial, todos publicam roteiros parecidos — e o público percebe em segundos
                  que aquilo é genérico.
                </p>
              </div>

              <div className="2xl:col-span-8 grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Caminho A */}
                <div className="p-7 sm:p-8 rounded-3xl bg-[#F3EFE6]/85 border border-[#3E2B1E]/12 space-y-5">
                  <div className="flex items-center justify-between border-b border-[#3E2B1E]/10 pb-4">
                    <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#6E5D4F]">
                      O QUE NÃO FUNCIONA MAIS
                    </span>
                    <span className="px-2.5 py-1 rounded-full bg-[#3E2B1E]/10 font-mono text-[10px] text-[#56463A]">
                      Textos genéricos
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#261810]">
                    Depender de textos prontos de IA ou pacotes padronizados
                  </h3>
                  <ul className="space-y-3 text-sm text-[#56463A]">
                    <li className="flex items-start gap-2.5">
                      <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                      <span>
                        Pede textos soltos ao ChatGPT e recebe roteiros artificiais, com frases
                        prontas que qualquer cliente reconhece e ignora.
                      </span>
                    </li>
                    <li className="flex items-start gap-2.5">
                      <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                      <span>
                        Ou contrata pacotes de posts que entregam artes bonitas, mas sem conhecer as
                        dúvidas reais de quem compra de você.
                      </span>
                    </li>
                    <li className="flex items-start gap-2.5">
                      <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                      <span>
                        Publica toda semana, mas recebe poucas mensagens de clientes realmente
                        interessados em contratar.
                      </span>
                    </li>
                  </ul>
                </div>

                {/* Caminho B */}
                <div className="p-7 sm:p-8 rounded-3xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/55 shadow-[0_28px_70px_-24px_rgba(10,10,12,0.35)] space-y-5">
                  <div className="flex items-center justify-between border-b border-[#FAF8F4]/12 pb-4">
                    <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#C7A96F] font-semibold">
                      MÉTODO MARCO ZERO
                    </span>
                    <span className="px-2.5 py-1 rounded-full bg-[#C7A96F] font-mono text-[10px] font-bold text-[#090909]">
                      Swipe File + Moldagem
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4]">
                    Estruturas do Swipe File moldadas com a sua experiência e a sua voz
                  </h3>
                  <ul className="space-y-3 text-sm text-[#FAF8F4]/90">
                    <li className="flex items-start gap-2.5">
                      <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        O Marco Zero organiza o estudo do seu <strong>Público, Posicionamento,
                        Mercado e Linha Editorial</strong> antes de sugerir qualquer roteiro.
                      </span>
                    </li>
                    <li className="flex items-start gap-2.5">
                      <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        Seleciona o modelo ideal entre <strong>mais de {SWIPE_VERIFIED_FLOOR} referências do Swipe File</strong>{" "}
                        e indica claramente os trechos para você moldar com a realidade do seu negócio.
                      </span>
                    </li>
                    <li className="flex items-start gap-2.5">
                      <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        Você publica um conteúdo <strong>claro, autoral e direto ao ponto</strong> —
                        que faz o cliente entender o seu valor de primeira.
                      </span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            4. COMO FUNCIONA — AS 3 FRENTES INTEGRADAS
            =================================================================== */}
        <section
          id="maquina"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12"
        >
          <div className="mz-shell">
            <div className="grid grid-cols-1 2xl:grid-cols-12 gap-8 2xl:gap-12 items-start">
              <div className="2xl:col-span-4 max-w-3xl 2xl:max-w-none space-y-3 2xl:sticky 2xl:top-24">
                <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#8A6832] font-bold">
                  COMO FUNCIONA NA PRÁTICA
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl 2xl:text-4xl min-[1920px]:text-5xl font-bold text-[#090909] leading-tight">
                  Três ferramentas integradas para o seu negócio.{" "}
                  <span className="text-[#8A6832]">Em um só lugar.</span>
                </h2>
                <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
                  Você não precisa perder horas tentando criar roteiros do zero nem pagar caro por
                  conteúdos rasos. O Marco Zero reúne pesquisa de público, monitoramento do seu
                  setor e modelos prontos para adaptar.
                </p>
              </div>

              <div className="2xl:col-span-8 grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Motor 1 */}
                <div className="rounded-3xl p-7 bg-[#FFFFFF]/95 border border-[#3E2B1E]/14 shadow-sm flex flex-col justify-between space-y-6">
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="w-10 h-10 rounded-2xl bg-[#111113] text-[#C7A96F] flex items-center justify-center">
                        <UserSearch className="w-5 h-5" />
                      </div>
                      <span className="font-mono text-xs font-bold text-[#8A6832]">
                        01 / PÚBLICO E ESTRATÉGIA
                      </span>
                    </div>
                    <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                      Entendemos o seu cliente e guiamos a sua criação
                    </h3>
                    <p className="text-sm text-[#56463A] leading-relaxed">
                      Analisamos as dúvidas e avaliações reais que o seu público deixa na Amazon,
                      YouTube, Reddit, Reclame Aqui e Google — e oferecemos{" "}
                      <strong className="text-[#261810]">
                        orientações práticas na plataforma
                      </strong>{" "}
                      sobre como estruturar e gravar cada conteúdo.
                    </p>
                  </div>
                  <div className="pt-4 border-t border-[#3E2B1E]/10 flex flex-wrap gap-1.5 font-mono text-[10px] text-[#56463A]">
                    {["Pesquisa de Público", "Posicionamento", "Linha Editorial", "Guia Prático"].map(
                      (src) => (
                        <span
                          key={src}
                          className="px-2.5 py-1 rounded-md bg-[#FAF8F4] border border-[#3E2B1E]/12 font-semibold"
                        >
                          {src}
                        </span>
                      )
                    )}
                  </div>
                </div>

                {/* Motor 2 */}
                <div className="rounded-3xl p-7 bg-[#FFFFFF]/95 border border-[#3E2B1E]/14 shadow-sm flex flex-col justify-between space-y-6">
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="w-10 h-10 rounded-2xl bg-[#111113] text-[#C7A96F] flex items-center justify-center">
                        <Radar className="w-5 h-5" />
                      </div>
                      <span className="font-mono text-xs font-bold text-[#8A6832]">
                        02 / RADAR DE MERCADO 24H
                      </span>
                    </div>
                    <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                      Assuntos em alta no seu setor acompanhados diariamente
                    </h3>
                    <p className="text-sm text-[#56463A] leading-relaxed">
                      O radar acompanha notícias das últimas 24h, buscas em crescimento e artigos
                      científicos da sua área — mostrando os temas que já estão chamando a atenção do
                      seu público com{" "}
                      <strong className="text-[#261810]">fontes reais e verificáveis</strong>.
                    </p>
                  </div>
                  <div className="pt-4 border-t border-[#3E2B1E]/10 flex flex-wrap gap-1.5 font-mono text-[10px] text-[#56463A]">
                    {["Buscas no Google", "Notícias 24h", "Vídeos em Alta", "Artigos e Estudos"].map(
                      (src) => (
                        <span
                          key={src}
                          className="px-2.5 py-1 rounded-md bg-[#FAF8F4] border border-[#3E2B1E]/12 font-semibold"
                        >
                          {src}
                        </span>
                      )
                    )}
                  </div>
                </div>

                {/* Motor 3 */}
                <div className="rounded-3xl p-7 bg-[#FFFFFF]/95 border border-[#3E2B1E]/14 shadow-sm flex flex-col justify-between space-y-6">
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="w-10 h-10 rounded-2xl bg-[#111113] text-[#C7A96F] flex items-center justify-center">
                        <BookOpen className="w-5 h-5" />
                      </div>
                      <span className="font-mono text-xs font-bold text-[#8A6832]">
                        03 / SWIPE FILE & MOLDAGEM
                      </span>
                    </div>
                    <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                      Um modelo do Swipe File moldado para cada objetivo do seu negócio
                    </h3>
                    <p className="text-sm text-[#56463A] leading-relaxed">
                      Nada de usar sempre o mesmo formato. Selecionamos entre mais de {SWIPE_VERIFIED_FLOOR} modelos do
                      Swipe File a estrutura ideal e <strong className="text-[#261810]">indicamos as chamadas para
                      ação (CTA) e cada trecho que você deve moldar</strong> com os dados do
                      seu negócio.
                    </p>
                  </div>
                  <div className="pt-4 border-t border-[#3E2B1E]/10 flex flex-wrap gap-1.5 font-mono text-[10px] text-[#56463A]">
                    {[`${SWIPE_VERIFIED_FLOOR}+ Modelos no Swipe File`, "Sugestões de CTA", "Trechos Editáveis", "Moldagem Autoral"].map(
                      (src) => (
                        <span
                          key={src}
                          className="px-2.5 py-1 rounded-md bg-[#FAF8F4] border border-[#3E2B1E]/12 font-semibold"
                        >
                          {src}
                        </span>
                      )
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            5. EXEMPLOS DE MOLDAGEM + SIMULADOR DE ROTEIRO
            =================================================================== */}
        <section
          id="moldagem"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-10">
            <div className="max-w-3xl space-y-3">
              <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                Um modelo diferente para cada objetivo. Moldado para a linguagem do seu mercado.
              </h2>
              <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
                Veja nos exemplos abaixo como o Marco Zero combina a estrutura do Swipe File com o
                seu negócio:{" "}
                <strong className="text-[#090909]">
                  sugerimos a chamada para ação e marcamos exatamente os trechos para você moldar
                </strong>{" "}
                com a realidade do seu público e do seu serviço.
              </p>
            </div>

            <XRayDemoCard />

            {/* Card Convite Inline: Simulador de Roteiro */}
            <div id="simulador" className="scroll-mt-24 space-y-6">
              <div className="p-6 sm:p-8 rounded-3xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 shadow-[0_24px_64px_-24px_rgba(10,10,12,0.3)] flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                <div className="space-y-2 max-w-2xl">
                  <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
                    <BarChart3 className="w-3.5 h-3.5" />
                    TESTE COM O SEU PRÓPRIO ROTEIRO
                  </div>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4] leading-snug">
                    Quer testar agora o potencial de alcance de um roteiro do seu negócio?
                  </h3>
                  <p className="text-xs sm:text-sm text-[#FAF8F4]/78 leading-relaxed">
                    Preencha os campos sugeridos no modelo e veja a avaliação em tempo real de
                    Interesse do Tema, Retenção nos 4s, Identificação com o Público, Curtidas,
                    Comentários e Conversão.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setIsSimulatorOpen((prev) => !prev)}
                  className="shrink-0 px-7 py-4 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 shadow-lg transition-all cursor-pointer"
                >
                  <BarChart3 className="w-4 h-4" />
                  {isSimulatorOpen
                    ? "Ocultar simulador de roteiro"
                    : "Testar meu roteiro e estimar alcance"}
                  <ChevronDown
                    className={`w-4 h-4 transition-transform duration-300 ${
                      isSimulatorOpen ? "rotate-180" : ""
                    }`}
                  />
                </button>
              </div>

              <AnimatePresence initial={false}>
                {isSimulatorOpen && (
                  <motion.div
                    key="inline-views-simulator"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.4, ease: "easeInOut" }}
                    className="overflow-hidden"
                  >
                    <RealTimeViewsSimulator />
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </section>

        {/* ===================================================================
            7. JORNADA DO CLIENTE + COMPARATIVO (LADO A LADO EM MONITORES 2160P / 4K)
            =================================================================== */}
        <section
          id="comparativo"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-16 min-[2000px]:space-y-0 min-[2000px]:grid min-[2000px]:grid-cols-12 min-[2000px]:gap-12 items-start">
            {/* Coluna 1 em 4K: Cinco etapas da jornada */}
            <div className="min-[2000px]:col-span-6 space-y-8">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#8A6832] font-bold">
                  JORNADA DE COMPRA CLARA
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl min-[2000px]:text-4xl font-bold text-[#090909] leading-tight">
                  Cinco passos para transformar visualizações em clientes decididos.
                </h2>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 min-[2000px]:grid-cols-2 gap-4">
                {MOVEMENT_LADDER.map((item) => (
                  <div
                    key={item.step}
                    className="p-6 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/14 shadow-sm flex flex-col justify-between space-y-4"
                  >
                    <div className="space-y-2.5">
                      <span className="font-mono text-xs font-bold text-[#8A6832]">
                        PASSO {item.step}
                      </span>
                      <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                        {item.name}
                      </h3>
                      <p className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold">
                        {item.subtitle}
                      </p>
                      <p className="text-xs text-[#56463A] leading-relaxed pt-1">
                        {item.detail}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Coluna 2 em 4K: Tabela comparativa */}
            <div className="min-[2000px]:col-span-6 space-y-8">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#8A6832] font-bold">
                  COMPARATIVO DIRETO
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl min-[2000px]:text-4xl font-bold text-[#090909] leading-tight">
                  Compare o Marco Zero com o ChatGPT solto e com agências tradicionais.
                </h2>
              </div>

              <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/15 overflow-hidden shadow-md">
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-[#3E2B1E]/12 bg-[#111113] text-[#FAF8F4]">
                        <th className="py-4 px-5 sm:px-6 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          O que você recebe
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#C7A96F] font-bold">
                          Marco Zero
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          ChatGPT / IA Comum
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          Agência / Social Media
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#3E2B1E]/10 text-xs sm:text-sm">
                      {COMPARISON_ROWS.map((row) => (
                        <tr key={row.feature} className="hover:bg-[#FAF8F4]/80 transition-colors">
                          <td className="py-4 px-5 sm:px-6 font-semibold text-[#261810]">
                            {row.feature}
                          </td>
                          <td className="py-4 px-5 font-bold text-[#090909]">
                            {row.mz === true ? (
                              <span className="inline-flex items-center gap-1.5 text-[#8A6832]">
                                <Check className="w-4 h-4" /> Sim, incluso
                              </span>
                            ) : (
                              <span className="font-mono text-xs text-[#8A6832] font-bold">
                                {row.mz}
                              </span>
                            )}
                          </td>
                          <td className="py-4 px-5 text-[#6E5D4F]">
                            {row.gpt === false ? (
                              <span className="text-[#6E5D4F]/60">Não possui</span>
                            ) : (
                              row.gpt
                            )}
                          </td>
                          <td className="py-4 px-5 text-[#6E5D4F]">
                            {row.agency === false ? (
                              <span className="text-[#6E5D4F]/60">Não possui</span>
                            ) : (
                              row.agency
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            9. PLANOS — R$ 29/MÊS EM DESTAQUE
            =================================================================== */}
        <section
          id="planos"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-12">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
              <div className="max-w-2xl space-y-3">
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                  Toda essa estrutura para o seu negócio. Por R$ 29 mensais.
                </h2>
                <p className="text-sm sm:text-base text-[#56463A]">
                  Menos de R$ 1 por dia para contar com Estudo de Público, Posicionamento, Linha
                  Editorial, Radar de Mercado e o Swipe File com Moldagem Autoral.
                </p>
              </div>

              <div className="inline-flex items-center p-1 rounded-full bg-[#FFFFFF] border border-[#3E2B1E]/15 self-start md:self-auto">
                <button
                  type="button"
                  onClick={() => setBillingCycle("monthly")}
                  className={`px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
                    billingCycle === "monthly"
                      ? "bg-[#111113] text-[#C7A96F]"
                      : "text-[#6E5D4F] hover:text-[#261810]"
                  }`}
                >
                  Mensal (R$ 29/mês)
                </button>
                <button
                  type="button"
                  onClick={() => setBillingCycle("annual")}
                  className={`px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
                    billingCycle === "annual"
                      ? "bg-[#111113] text-[#C7A96F]"
                      : "text-[#6E5D4F] hover:text-[#261810]"
                  }`}
                >
                  Anual <span className="font-mono text-[10px] opacity-85">(-29%)</span>
                </button>
              </div>
            </div>

            {/* Palco Interativo de Planos: R$ 29/mês no centro em destaque máximo, ofertas mais caras recuadas ao fundo */}
            <div className="space-y-6">
              {/* Controles de Navegação Lateral para Inspecionar Cada Oferta */}
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-1.5">
                  {PLANS.map((p, idx) => {
                    const isFocused = idx === focusedPlanIndex;
                    return (
                      <button
                        key={p.id}
                        type="button"
                        onClick={() => setFocusedPlanIndex(idx)}
                        className={`px-3.5 py-1.5 rounded-full text-xs font-bold transition-all cursor-pointer ${
                          isFocused
                            ? "bg-[#111113] text-[#C7A96F] shadow-sm"
                            : "bg-[#FFFFFF] text-[#6E5D4F] border border-[#3E2B1E]/12 hover:text-[#261810]"
                        }`}
                      >
                        {p.name}
                      </button>
                    );
                  })}
                </div>

                <div className="flex items-center gap-2">
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] hidden sm:inline">
                    Passe para o lado para comparar
                  </span>
                  <button
                    type="button"
                    onClick={() => handleStepPlan(-1)}
                    aria-label="Plano anterior"
                    className="w-9 h-9 rounded-full bg-[#FFFFFF] hover:bg-[#111113] hover:text-[#C7A96F] border border-[#3E2B1E]/15 flex items-center justify-center transition-all cursor-pointer"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleStepPlan(1)}
                    aria-label="Próximo plano"
                    className="w-9 h-9 rounded-full bg-[#FFFFFF] hover:bg-[#111113] hover:text-[#C7A96F] border border-[#3E2B1E]/15 flex items-center justify-center transition-all cursor-pointer"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* 3 Cards com Profundidade: Centro em Foco Total (z-20) + Laterais Recuados com Menor Contraste */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 lg:gap-4 items-center pt-5">
                {[-1, 0, 1].map((offset) => {
                  const planIndex = (focusedPlanIndex + offset + PLANS.length) % PLANS.length;
                  const plan = PLANS[planIndex];
                  const isCenter = offset === 0;
                  const effectiveCycle = plan.annualOnly ? "annual" : billingCycle;
                  const displayPrice =
                    effectiveCycle === "annual" ? plan.annualTotal : plan.monthly;
                  const planUrls = checkoutUrls[plan.id] || checkoutUrls[plan.legacyId];
                  const directUrl =
                    effectiveCycle === "annual" ? planUrls?.annual : planUrls?.monthly;
                  const trialHref = `/trial?plan=${plan.id}&cycle=${effectiveCycle}`;

                  return (
                    <div
                      key={plan.id}
                      onClick={() => {
                        if (!isCenter) setFocusedPlanIndex(planIndex);
                      }}
                      className={`relative rounded-3xl p-7 sm:p-8 flex flex-col justify-between space-y-7 transition-all duration-500 ${
                        isCenter
                          ? "bg-[#111113] text-[#FAF8F4] border-2 border-[#C7A96F] shadow-[0_36px_90px_-24px_rgba(10,10,12,0.5)] lg:scale-[1.04] z-20"
                          : "bg-[#EFEAE0]/75 text-[#56463A] border border-[#3E2B1E]/10 lg:scale-[0.9] opacity-60 hover:opacity-90 hover:scale-[0.93] z-10 cursor-pointer"
                      }`}
                    >
                      {/* Caixinha de destaque posicionada FORA do título (nunca quebra linha) */}
                      {plan.badge && (
                        <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 z-30">
                          <span
                            className={`inline-block whitespace-nowrap px-4 py-1 rounded-full font-mono text-[10px] font-bold uppercase tracking-wider shadow-md ${
                              isCenter
                                ? "bg-[#C7A96F] text-[#090909]"
                                : "bg-[#FAF8F4] text-[#6E5D4F] border border-[#3E2B1E]/15"
                            }`}
                          >
                            {plan.id === "pro"
                              ? `${transformedCount.toLocaleString("pt-BR")} negócios atendidos`
                              : plan.badge}
                          </span>
                        </div>
                      )}

                      <div className="space-y-5 pt-1">
                        <div className="space-y-2">
                          <h3
                            className={`font-abhaya text-2xl sm:text-3xl font-bold leading-tight ${
                              isCenter ? "text-[#FAF8F4]" : "text-[#261810]"
                            }`}
                          >
                            {plan.name}
                          </h3>
                          <p
                            className={`text-xs leading-relaxed ${
                              isCenter ? "text-[#FAF8F4]/80" : "text-[#6E5D4F]"
                            }`}
                          >
                            {plan.tagline}
                          </p>
                        </div>

                        <div className="pt-3 border-t border-current/12">
                          <div className="flex items-baseline gap-1.5">
                            <span className="font-mono text-xs opacity-75">R$</span>
                            <span className="font-mono text-4xl sm:text-5xl font-bold tracking-tight">
                              {displayPrice.toLocaleString("pt-BR")}
                            </span>
                            <span className="text-xs font-semibold opacity-80">
                              {effectiveCycle === "annual" ? "/ano" : "/mês"}
                            </span>
                          </div>
                          <p className="font-mono text-[11px] opacity-75 mt-1.5">
                            {plan.annualOnly
                              ? `Plano Anual Completo (equiv. R$ ${plan.annualMonthly
                                  .toFixed(2)
                                  .replace(".", ",")}/mês)`
                              : effectiveCycle === "monthly"
                              ? "Ou R$ 247/ano no ciclo anual (economize 29%)"
                              : `Pagamento único anual (equiv. R$ ${plan.annualMonthly
                                  .toFixed(2)
                                  .replace(".", ",")}/mês)`}
                          </p>
                        </div>

                        <ul className="space-y-2.5 text-xs leading-relaxed">
                          {plan.items.map((item) => (
                            <li key={item} className="flex items-start gap-2.5">
                              <Check
                                className={`w-4 h-4 shrink-0 mt-0.5 ${
                                  isCenter ? "text-[#C7A96F]" : "text-[#8A6832]/75"
                                }`}
                              />
                              <span className={isCenter ? "text-[#FAF8F4]/92" : "text-[#56463A]"}>
                                {item}
                              </span>
                            </li>
                          ))}
                        </ul>
                      </div>

                      {!isCenter ? (
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            setFocusedPlanIndex(planIndex);
                          }}
                          className="w-full py-3.5 px-5 rounded-full bg-[#FFFFFF] hover:bg-[#261810] hover:text-[#FAF8F4] text-[#261810] border border-[#3E2B1E]/18 text-xs font-bold inline-flex items-center justify-center gap-2 transition-all cursor-pointer"
                        >
                          Ver detalhes deste plano
                          <ArrowRight className="w-3.5 h-3.5" />
                        </button>
                      ) : directUrl ? (
                        <div className="space-y-2.5">
                          <a
                            href={directUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="w-full py-4 px-5 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all shadow-lg"
                          >
                            {effectiveCycle === "annual" && plan.id === "pro"
                              ? "Ativar Plano Anual (R$ 247/ano)"
                              : plan.cta}{" "}
                            · Pix ou Cartão
                            <ArrowRight className="w-3.5 h-3.5" />
                          </a>
                          <Link
                            href={trialHref}
                            className="block text-center text-[11px] text-[#FAF8F4]/75 underline underline-offset-2 transition-opacity hover:opacity-100"
                          >
                            ou iniciar 7 dias gratuitos sem cartão
                          </Link>
                        </div>
                      ) : (
                        <Link
                          href={trialHref}
                          className="w-full py-4 px-5 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all shadow-lg"
                        >
                          {plan.cta}
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Faixa Institucional de Garantias */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4">
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <ShieldCheck className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">Fontes reais e verificáveis</h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Toda informação do Estudo de Público e cada notícia do Radar trazem fonte pública para consulta.
                  </p>
                </div>
              </div>
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <Lock className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">Dados protegidos e 2FA</h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Seus estudos de Público, Posicionamento e Linha Editorial ficam salvos e isolados na sua conta.
                  </p>
                </div>
              </div>
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <Sliders className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">15 dias de garantia</h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Cancelamento simples, sem letras miúdas e com{" "}
                    <Link href="/seguranca" className="text-[#8A6832] font-semibold underline">
                      política de segurança transparente
                    </Link>
                    .
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            10. CHAMADA FINAL
            =================================================================== */}
        <section className="py-16 sm:py-24 bg-[#111113] text-[#FAF8F4]">
          <div className="max-w-3xl mx-auto px-5 sm:px-8 text-center space-y-6">
            <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#FAF8F4] leading-tight">
              A diferença entre publicar sem direção e atrair clientes qualificados começa no próximo conteúdo.
            </h2>
            <p className="text-sm sm:text-base text-[#FAF8F4]/78 leading-relaxed">
              Use o Marco Zero para estudar seu público, acompanhar seu mercado e adaptar modelos testados para o seu negócio hoje mesmo.
            </p>
            <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3.5">
              <a
                href="#planos"
                className="w-full sm:w-auto px-8 py-4 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-sm font-bold inline-flex items-center justify-center gap-2 transition-all"
              >
                Começar Agora
                <ArrowRight className="w-4 h-4" />
              </a>
              <Link
                href="/login"
                className="w-full sm:w-auto px-7 py-4 rounded-full bg-[#1C1C20] hover:bg-[#2A2A30] text-[#FAF8F4] border border-[#FAF8F4]/15 text-sm font-semibold inline-flex items-center justify-center gap-2 transition-all"
              >
                Já sou cliente · Entrar
              </Link>
            </div>
          </div>
        </section>
      </main>

      {/* =====================================================================
          RODAPÉ INSTITUCIONAL
          ===================================================================== */}
      <footer className="relative z-10 border-t border-[#3E2B1E]/12 bg-[#F3EFE6] pb-24 lg:pb-0">
        <div className="mz-shell py-10 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-[#6E5D4F]">
          <div className="flex items-center gap-2.5">
            <MarcoZeroMark className="w-4 h-4" />
            <span className="font-abhaya text-lg font-bold text-[#261810]">marco zero.</span>
            <span className="opacity-60">© 2026</span>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-5">
            <Link href="/seguranca" className="hover:text-[#261810] transition-colors">
              Segurança e Privacidade
            </Link>
            <Link href="/changelog" className="hover:text-[#261810] transition-colors">
              Atualizações
            </Link>
            <Link href="/login" className="hover:text-[#261810] font-semibold transition-colors">
              Acessar plataforma
            </Link>
          </div>
        </div>
      </footer>

      {/* =====================================================================
          MODAL: "VER ESTRUTURA DESTA PÁGINA" (SWIPE FILE & MOLDAGEM)
          ===================================================================== */}
      {showPageXRay && (
        <div
          className="fixed inset-0 z-50 bg-[#090909]/70 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setShowPageXRay(false)}
        >
          <div
            className="max-w-2xl w-full rounded-3xl bg-[#FAF8F4] border border-[#C7A96F]/55 shadow-2xl p-6 sm:p-8 space-y-5"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4 border-b border-[#3E2B1E]/12 pb-4">
              <div>
                <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8A6832] font-bold">
                  ESTRUTURA DO SWIPE FILE PRONTA PARA MOLDAGEM
                </div>
                <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909] mt-1">
                  Molde a estrutura desta página para a sua área
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setShowPageXRay(false)}
                className="p-2 rounded-full hover:bg-[#3E2B1E]/8 text-[#6E5D4F] cursor-pointer"
                aria-label="Fechar modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <p className="text-xs text-[#56463A] leading-relaxed">
              Abaixo está a <strong className="text-[#261810]">estrutura de moldagem desta página</strong>{" "}
              com os campos editáveis marcados entre colchetes. Copie para usar hoje ou deixe o
              Marco Zero sugerir automaticamente com base no estudo do seu público:
            </p>

            <pre className="p-4 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/35 text-xs whitespace-pre-wrap font-mono leading-relaxed max-h-[300px] overflow-y-auto">
              {PAGE_50_50_TEMPLATE}
            </pre>

            <div className="pt-2 flex flex-wrap items-center justify-between gap-3">
              <button
                type="button"
                onClick={handleCopyPageModel}
                className="px-5 py-3 rounded-full bg-[#111113] hover:bg-[#261810] text-[#C7A96F] text-xs font-bold inline-flex items-center gap-2 cursor-pointer transition-all"
              >
                {copiedPageModel ? (
                  <>
                    <Check className="w-4 h-4 text-emerald-400" />
                    Estrutura Copiada!
                  </>
                ) : (
                  <>
                    <Copy className="w-4 h-4" />
                    Copiar Estrutura Desta Página
                  </>
                )}
              </button>

              <a
                href="#simulador"
                onClick={() => {
                  setShowPageXRay(false);
                  setIsSimulatorOpen(true);
                }}
                className="px-5 py-3 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center gap-1.5 transition-all"
              >
                Testar meu roteiro e estimar alcance
                <ArrowRight className="w-3.5 h-3.5" />
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
