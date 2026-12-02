"use client";

import React, { useState, useMemo } from "react";
import {
  ArrowRight,
  Award,
  BarChart3,
  CheckCircle2,
  Eye,
  Heart,
  Lock,
  MessageCircle,
  Play,
  Send,
  Sliders,
  TrendingUp,
  Users,
} from "lucide-react";

interface DIYTemplatePreset {
  id: string;
  label: string;
  letterRef: string;
  defaultNiche: string;
  hookHint: string;
  hookTemplate: string;
  mythHint: string;
  mythTemplate: string;
  mechanismHint: string;
  mechanismTemplate: string;
  ctaHint: string;
  ctaTemplate: string;
}

const DIY_PRESETS: DIYTemplatePreset[] = [
  {
    id: "carta_01_bifurcacao",
    label: "Estrutura 1 · Bifurcação de Destinos (Carta nº 01)",
    letterRef: "Baseada em Martin Conroy · Ideal para Reels de Alto Alcance",
    defaultNiche: "Nutrição & Emagrecimento",
    hookHint: "Altere os colchetes com dois perfis do seu nicho e resultados opostos:",
    hookTemplate:
      "Temos lado a lado duas pessoas igualmente [disciplinadas na dieta]. Uma já [eliminou 10kg sem sofrer]. A outra ainda [vive presa no efeito sanfona]. O que separou as duas?",
    mythHint: "Negue as 3 falsas soluções que todo mundo repete no seu mercado:",
    mythTemplate:
      "Não é [metabolismo lento], nem [treinar duas horas por dia], tampouco [cortar carboidrato à noite]. O resultado não responde a quem faz força no erro — responde a quem corrige [o estímulo inflamatório certo].",
    mechanismHint: "Explique em 1 frase o seu mecanismo ou jeito único de resolver:",
    mechanismTemplate:
      "Quando você para de [contar calorias às cegas] e ajusta [a janela de saciedade e a combinação proteica que aplicamos no consultório], o corpo destrava sem guerra contra a fome.",
    ctaHint: "Defina a palavra-chave para o público comentar e chamar você:",
    ctaTemplate:
      "Comente METABOLISMO aqui embaixo que eu te envio no Direct os 3 ajustes práticos que faço na primeira consulta.",
  },
  {
    id: "carta_14_mecanismo_oculto",
    label: "Estrutura 2 · A Causa Invisível (Carta nº 14)",
    letterRef: "Baseada em Eugene Schwartz · Ideal para Quebra de Objeção & Autoridade",
    defaultNiche: "Medicina, Saúde & Estética",
    hookHint: "Descreva a frustração de quem já tentou o padrão do mercado sem sucesso:",
    hookTemplate:
      "Você faz [todos os exames de rotina], ouve que está tudo 'dentro do normal', mas continua sofrendo todo dia com [cansaço extremo e falta de foco às 15h]. Por que ninguém encontra a causa?",
    mythHint: "Mostre por que a avaliação rasa do mercado não enxerga o problema:",
    mythTemplate:
      "O erro não está em você — está em avaliar apenas [marcadores básicos de convênio em consultas de 10 minutos] que só detectam doença instalada, não queda de performance.",
    mechanismHint: "Apresente o marcador ou protocolo que só você olha:",
    mechanismTemplate:
      "Quando investigamos [a conversão hormonal celular e a reserva de micronutrientes que o exame comum ignora], devolvemos em semanas a energia que você achava ter perdido.",
    ctaHint: "Convide para comentar uma palavra e receber sua lista ou triagem:",
    ctaTemplate:
      "Comente DIAGNOSTICO aqui embaixo que minha equipe te envia no Direct a lista dos 7 marcadores que você deveria exigir.",
  },
  {
    id: "carta_27_vazamento_invisivel",
    label: "Estrutura 3 · O Vazamento Silencioso (Carta nº 27)",
    letterRef: "Baseada em Gary Bencivenga · Ideal para B2B, Consultores, Advogados e Serviços",
    defaultNiche: "Consultoria, Direito & Negócios B2B",
    hookHint: "Aponte o paradoxo de quem trabalha muito e vê pouco resultado líquido:",
    hookTemplate:
      "Sua empresa bateu recorde de [faturamento bruto este ano], a equipe trabalha no limite, mas quando chega o dia 30 [sobra menos lucro no caixa do que quando a operação era menor]. Onde está o ralo?",
    mythHint: "Desmonte a solução ingênua que 9 em cada 10 concorrentes tentam:",
    mythTemplate:
      "Não adianta tentar resolver isso [apenas vendendo mais volume] ou [cortando despesas pequenas]. Escalar contratos com [margem mal calculada e escopo aberto] só multiplica o prejuízo.",
    mechanismHint: "Mostre a alavanca exata da sua consultoria ou assessoria:",
    mechanismTemplate:
      "Quando auditamos [os 20% de clientes e processos que drenam 75% do tempo operacional e reestruturamos sua oferta principal], o lucro líquido dobra sem contratar ninguém.",
    ctaHint: "Chame o decisor para comentar e receber seu diagnóstico:",
    ctaTemplate:
      "Comente MARGEM aqui embaixo que eu te envio no Direct a matriz de diagnóstico que aplicamos nos nossos clientes.",
  },
];

interface SimulationAxis {
  id: string;
  label: string;
  score: number;
  benchmark: string;
  diagnosis: string;
}

interface SimulationResult {
  overall_score: number;
  baseline_without_mz_views: number;
  projected_views_min: number;
  projected_views_max: number;
  projected_views_mid: number;
  growth_multiplier: number;
  projected_likes: number;
  projected_saves: number;
  projected_comments: number;
  projected_qualified_dms: number;
  projected_new_clients_range: string;
  axes: SimulationAxis[];
}

function computeLocalFallbackSimulation(params: {
  niche: string;
  followersBand: string;
  hook: string;
  myth: string;
  mechanism: string;
  cta: string;
}): SimulationResult {
  const full = `${params.hook} ${params.myth} ${params.mechanism} ${params.cta}`;
  const hasQuestion = params.hook.includes("?");
  const hasNumbers = /\d+/.test(full);
  const hasUppercaseKeyword = /\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}\b/.test(params.cta);

  const retention = Math.min(97, 78 + (hasQuestion ? 8 : 0) + (hasNumbers ? 6 : 0));
  const identification = Math.min(96, 82 + (params.myth.length > 60 ? 8 : 3));
  const timing = Math.min(95, 80 + (hasNumbers ? 8 : 2) + (params.niche.length > 3 ? 4 : 0));
  const likesSaves = Math.min(96, 81 + (params.mechanism.length > 65 ? 9 : 4));
  const comments = Math.min(97, 76 + (hasUppercaseKeyword ? 14 : 5));
  const action = Math.min(96, 83 + (params.cta.length > 40 ? 9 : 3));

  const overall = Number(
    (
      retention * 0.25 +
      identification * 0.2 +
      timing * 0.15 +
      likesSaves * 0.15 +
      comments * 0.12 +
      action * 0.13
    ).toFixed(1)
  );

  const multMap: Record<string, number> = {
    upto_5k: 1.0,
    "5k_25k": 1.45,
    "25k_100k": 2.15,
    over_100k: 3.4,
  };
  const mult = multMap[params.followersBand] || 1.35;
  const viralFactor = Math.pow(overall / 100, 2.6) * 260000 * mult;
  const minViews = Math.round(Math.max(42000, viralFactor * 0.72) / 100) * 100;
  const maxViews = Math.round(Math.max(105000, viralFactor * 1.38) / 100) * 100;
  const midViews = Math.round((minViews + maxViews) / 200) * 100;
  const baseline = Math.round(950 * mult);

  const likes = Math.round(midViews * 0.088);
  const saves = Math.round(midViews * 0.046);
  const comm = Math.round(midViews * 0.0085);
  const dms = Math.round(comm * 0.62);
  const cMin = Math.max(3, Math.round(dms * 0.09));
  const cMax = Math.max(7, Math.round(dms * 0.18));

  return {
    overall_score: overall,
    baseline_without_mz_views: baseline,
    projected_views_min: minViews,
    projected_views_max: maxViews,
    projected_views_mid: midViews,
    growth_multiplier: Number((midViews / Math.max(1, baseline)).toFixed(1)),
    projected_likes: likes,
    projected_saves: saves,
    projected_comments: comm,
    projected_qualified_dms: dms,
    projected_new_clients_range: `${cMin} a ${cMax} novos clientes`,
    axes: [
      {
        id: "retention",
        label: "Retenção nos Primeiros 4 Segundos",
        score: retention,
        benchmark: "Média sem estrutura: 24%",
        diagnosis: "Abertura de contraste imediato que trava o polegar do público no feed.",
      },
      {
        id: "identification",
        label: "Identificação Imediata com o Público",
        score: identification,
        benchmark: "Média IA comum: 31%",
        diagnosis: "Fala sobre o problema real do dia a dia e mostra por que as tentativas comuns falham.",
      },
      {
        id: "timing",
        label: "Timing & Relevância do Assunto",
        score: timing,
        benchmark: "Média do mercado: 40%",
        diagnosis: `Alinhado às dúvidas de maior urgência hoje em ${params.niche}.`,
      },
      {
        id: "likes_saves",
        label: "Potencial de Curtidas & Salvamentos",
        score: likesSaves,
        benchmark: "Média do mercado: 28%",
        diagnosis: "Revelação de mecanismo único que faz o seguidor salvar e compartilhar.",
      },
      {
        id: "comments",
        label: "Gatilho de Comentários & Algoritmo",
        score: comments,
        benchmark: "Média do mercado: 19%",
        diagnosis: "Comando de palavra-chave de baixa fricção dispara sinais de distribuição.",
      },
      {
        id: "action",
        label: "Impacto para Provocar Ação (Clientes)",
        score: action,
        benchmark: "Média do mercado: 22%",
        diagnosis: "Converte visualizações em conversas reais de compra no Direct/WhatsApp.",
      },
    ],
  };
}

export function RealTimeViewsSimulator() {
  const [selectedPresetId, setSelectedPresetId] = useState<string>(DIY_PRESETS[0].id);
  const [niche, setNiche] = useState<string>(DIY_PRESETS[0].defaultNiche);
  const [followersBand, setFollowersBand] = useState<string>("5k_25k");

  const [hookText, setHookText] = useState<string>(DIY_PRESETS[0].hookTemplate);
  const [mythText, setMythText] = useState<string>(DIY_PRESETS[0].mythTemplate);
  const [mechanismText, setMechanismText] = useState<string>(DIY_PRESETS[0].mechanismTemplate);
  const [ctaText, setCtaText] = useState<string>(DIY_PRESETS[0].ctaTemplate);

  // Dados do Lead
  const [leadName, setLeadName] = useState<string>("");
  const [leadEmail, setLeadEmail] = useState<string>("");
  const [leadPhone, setLeadPhone] = useState<string>("");

  const [isSimulating, setIsSimulating] = useState<boolean>(false);
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [errorMsg, setErrorMsg] = useState<string>("");

  const activePreset =
    DIY_PRESETS.find((p) => p.id === selectedPresetId) || DIY_PRESETS[0];

  const handleSelectPreset = (preset: DIYTemplatePreset) => {
    setSelectedPresetId(preset.id);
    setNiche(preset.defaultNiche);
    setHookText(preset.hookTemplate);
    setMythText(preset.mythTemplate);
    setMechanismText(preset.mechanismTemplate);
    setCtaText(preset.ctaTemplate);
    setResult(null);
  };

  // Pré-medidor em tempo real enquanto o visitante edita os campos
  const liveReadyMeter = useMemo(() => {
    let score = 58;
    if (hookText.trim().length > 35) score += 10;
    if (hookText.includes("?")) score += 6;
    if (mythText.trim().length > 45) score += 9;
    if (mechanismText.trim().length > 45) score += 9;
    if (ctaText.trim().length > 25) score += 7;
    return Math.min(98, score);
  }, [hookText, mythText, mechanismText, ctaText]);

  const handleRunSimulation = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");

    if (!leadName.trim() || !leadEmail.trim() || !leadPhone.trim()) {
      setErrorMsg("Preencha seu nome, e-mail e WhatsApp para liberar o cálculo completo da simulação.");
      return;
    }

    setIsSimulating(true);
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

    try {
      const res = await fetch(`${apiUrl}/api/public/simulate-views`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: leadName.trim(),
          email: leadEmail.trim(),
          phone: leadPhone.trim(),
          niche: niche.trim() || "Especialista",
          followers_band: followersBand,
          swipe_template_id: selectedPresetId,
          hook_text: hookText.trim(),
          myth_break_text: mythText.trim(),
          mechanism_text: mechanismText.trim(),
          cta_text: ctaText.trim(),
        }),
      });

      if (res.ok) {
        const data = await res.json();
        if (data?.simulation) {
          setResult(data.simulation);
          setIsSimulating(false);
          return;
        }
      }
      // Fallback empírico instantâneo caso o servidor esteja indisponível
      setResult(
        computeLocalFallbackSimulation({
          niche: niche.trim() || "Seu Nicho",
          followersBand,
          hook: hookText,
          myth: mythText,
          mechanism: mechanismText,
          cta: ctaText,
        })
      );
    } catch {
      setResult(
        computeLocalFallbackSimulation({
          niche: niche.trim() || "Seu Nicho",
          followersBand,
          hook: hookText,
          myth: mythText,
          mechanism: mechanismText,
          cta: ctaText,
        })
      );
    } finally {
      setIsSimulating(false);
    }
  };

  return (
    <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/15 shadow-[0_32px_90px_-28px_rgba(10,10,12,0.18)] overflow-hidden">
      {/* Topo do Simulador */}
      <div className="px-5 sm:px-8 py-6 bg-[#111113] text-[#FAF8F4] border-b border-[#C7A96F]/30 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.18em] text-[#C7A96F] font-bold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            TESTE PRÁTICO · SIMULADOR DE ALCANCE, RETENÇÃO E CONVERSÃO
          </div>
          <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4]">
            Molde a estrutura do Swipe File abaixo e veja a estimativa de alcance do seu roteiro
          </h3>
        </div>

        <div className="shrink-0 px-4 py-2.5 rounded-2xl bg-[#1C1C20] border border-[#C7A96F]/35 flex items-center gap-3">
          <BarChart3 className="w-5 h-5 text-[#C7A96F]" />
          <div>
            <div className="font-mono text-[9px] uppercase tracking-wider text-[#FAF8F4]/70">
              Força do Roteiro
            </div>
            <div className="font-mono text-lg font-bold text-[#C7A96F]">
              {liveReadyMeter}/100 <span className="text-[11px] text-[#FAF8F4]/80">· Boa Retenção</span>
            </div>
          </div>
        </div>
      </div>

      {/* Passo 1: Escolha da Estrutura do Swipe File */}
      <div className="px-5 sm:px-8 py-4 bg-[#FAF8F4] border-b border-[#3E2B1E]/10 flex flex-col xl:flex-row xl:items-center justify-between gap-3">
        <span className="font-mono text-[11px] uppercase tracking-wider text-[#8A6832] font-bold">
          1. Escolha uma das estruturas do Swipe File para servir de base:
        </span>
        <div className="flex flex-wrap items-center gap-2">
          {DIY_PRESETS.map((preset) => {
            const active = preset.id === selectedPresetId;
            return (
              <button
                key={preset.id}
                type="button"
                onClick={() => handleSelectPreset(preset)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer border ${
                  active
                    ? "bg-[#261810] text-[#C7A96F] border-[#261810] shadow-sm"
                    : "bg-[#FFFFFF] text-[#261810] border-[#3E2B1E]/15 hover:border-[#8A6832]"
                }`}
              >
                {preset.label}
              </button>
            );
          })}
        </div>
      </div>

      <form onSubmit={handleRunSimulation} className="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-[#3E2B1E]/12">
        {/* ESQUERDA: Editor de Moldagem onde o visitante altera os pontos entre colchetes */}
        <div className="lg:col-span-7 2xl:col-span-8 p-6 sm:p-8 space-y-5 bg-[#FFFFFF]">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-[#3E2B1E]/10">
            <div>
              <div className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-bold">
                2. MOLDE OS TRECHOS ENTRE [COLCHETES] COM OS DADOS DO SEU NEGÓCIO
              </div>
              <p className="text-xs text-[#6E5D4F] mt-0.5">{activePreset.letterRef}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 text-xs">
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold mb-1">
                Sua Área ou Profissão
              </label>
              <input
                type="text"
                required
                value={niche}
                onChange={(e) => setNiche(e.target.value)}
                placeholder="Ex.: Nutrição, Medicina, Direito, Arquitetura..."
                className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 font-semibold text-[#261810] focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold mb-1">
                Seu Tamanho Atual de Perfil
              </label>
              <select
                value={followersBand}
                onChange={(e) => setFollowersBand(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/18 font-semibold text-[#261810] focus:outline-none focus:border-[#8A6832]"
              >
                <option value="upto_5k">Iniciante / Até 5 mil seguidores</option>
                <option value="5k_25k">5 mil a 25 mil seguidores</option>
                <option value="25k_100k">25 mil a 100 mil seguidores</option>
                <option value="over_100k">Mais de 100 mil seguidores</option>
              </select>
            </div>
          </div>

          {/* 4 Blocos Editáveis do Roteiro 50/50 (Grid 2x2 em 1080p/2160p para não esticar) */}
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 text-xs">
            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-1.5">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    00:00 – 00:04 · ABERTURA DE ATENÇÃO
                  </span>
                  <span className="font-mono text-[10px] text-[#6E5D4F]">65% da Retenção</span>
                </div>
                <p className="text-[11px] text-[#6E5D4F]">{activePreset.hookHint}</p>
              </div>
              <textarea
                rows={3}
                required
                value={hookText}
                onChange={(e) => setHookText(e.target.value)}
                className="w-full p-3 rounded-xl bg-[#FFFFFF] border border-[#8A6832]/35 text-xs text-[#261810] font-medium leading-relaxed focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-1.5">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    00:04 – 00:20 · EXPLICAÇÃO DO PROBLEMA
                  </span>
                  <span className="font-mono text-[10px] text-[#6E5D4F]">Gera Identificação</span>
                </div>
                <p className="text-[11px] text-[#6E5D4F]">{activePreset.mythHint}</p>
              </div>
              <textarea
                rows={3}
                required
                value={mythText}
                onChange={(e) => setMythText(e.target.value)}
                className="w-full p-3 rounded-xl bg-[#FFFFFF] border border-[#8A6832]/35 text-xs text-[#261810] font-medium leading-relaxed focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-1.5">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    00:20 – 00:42 · SEU MÉTODO E SOLUÇÃO
                  </span>
                  <span className="font-mono text-[10px] text-[#6E5D4F]">Gera Salvamentos</span>
                </div>
                <p className="text-[11px] text-[#6E5D4F]">{activePreset.mechanismHint}</p>
              </div>
              <textarea
                rows={3}
                required
                value={mechanismText}
                onChange={(e) => setMechanismText(e.target.value)}
                className="w-full p-3 rounded-xl bg-[#FFFFFF] border border-[#8A6832]/35 text-xs text-[#261810] font-medium leading-relaxed focus:outline-none focus:border-[#8A6832]"
              />
            </div>

            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-1.5">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase text-[#8A6832]">
                    00:42 – 00:55 · CHAMADA PARA AÇÃO (CTA)
                  </span>
                  <span className="font-mono text-[10px] text-[#6E5D4F]">Direct / WhatsApp</span>
                </div>
                <p className="text-[11px] text-[#6E5D4F]">{activePreset.ctaHint}</p>
              </div>
              <textarea
                rows={3}
                required
                value={ctaText}
                onChange={(e) => setCtaText(e.target.value)}
                className="w-full p-3 rounded-xl bg-[#FFFFFF] border border-[#8A6832]/35 text-xs text-[#261810] font-medium leading-relaxed focus:outline-none focus:border-[#8A6832]"
              />
            </div>
          </div>
        </div>

        {/* DIREITA: Captura do Lead + Resultado da Simulação de Views & 6 Eixos */}
        <div className="lg:col-span-5 2xl:col-span-4 p-6 sm:p-8 bg-[#FAF8F4] flex flex-col justify-between space-y-6">
          {!result ? (
            <div className="space-y-5">
              <div className="space-y-1.5 border-b border-[#3E2B1E]/12 pb-4">
                <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8A6832] font-bold">
                  3. SIMULE O ALCANCE DO SEU ROTEIRO AGORA
                </span>
                <h4 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909]">
                  Veja quantas views, comentários e clientes essa peça pode gerar
                </h4>
                <p className="text-xs text-[#56463A] leading-relaxed">
                  Nosso motor analisa o <strong>Timing do assunto</strong>, a{" "}
                  <strong>Retenção de 4 segundos</strong>, a <strong>Identificação</strong>, as{" "}
                  <strong>Curtidas/Salvamentos</strong>, os <strong>Comentários</strong> e o{" "}
                  <strong>Impacto para provocar ação</strong> do roteiro que você montou ao lado.
                </p>
              </div>

              {/* Preview bloqueado instigante */}
              <div className="p-4 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/40 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#C7A96F] font-bold">
                    PRÉVIA DO CÁLCULO PARA {niche.toUpperCase() || "SEU NICHO"}
                  </span>
                  <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-mono text-[10px] font-bold">
                    Pronto para calcular
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-2.5 text-xs">
                  <div className="p-3 rounded-xl bg-[#1C1C20] border border-[#FAF8F4]/10">
                    <div className="text-[10px] text-[#FAF8F4]/60 font-mono">Views Projetadas</div>
                    <div className="font-mono text-base font-bold text-[#C7A96F] mt-0.5 flex items-center gap-1.5">
                      <Lock className="w-3.5 h-3.5" /> Liberar cálculo
                    </div>
                  </div>
                  <div className="p-3 rounded-xl bg-[#1C1C20] border border-[#FAF8F4]/10">
                    <div className="text-[10px] text-[#FAF8F4]/60 font-mono">Novos Clientes</div>
                    <div className="font-mono text-base font-bold text-[#C7A96F] mt-0.5 flex items-center gap-1.5">
                      <Lock className="w-3.5 h-3.5" /> Liberar cálculo
                    </div>
                  </div>
                </div>
              </div>

              {/* Formulário de Lead */}
              <div className="space-y-3.5 text-xs">
                <div>
                  <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold mb-1">
                    Seu Nome *
                  </label>
                  <input
                    type="text"
                    required
                    value={leadName}
                    onChange={(e) => setLeadName(e.target.value)}
                    placeholder="Como devemos chamar você?"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/18 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                  />
                </div>

                <div>
                  <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold mb-1">
                    Seu Melhor E-mail *
                  </label>
                  <input
                    type="email"
                    required
                    value={leadEmail}
                    onChange={(e) => setLeadEmail(e.target.value)}
                    placeholder="voce@seuemail.com.br"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/18 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                  />
                </div>

                <div>
                  <label className="block font-mono text-[10px] uppercase tracking-wider text-[#56463A] font-bold mb-1">
                    Seu WhatsApp (com DDD) *
                  </label>
                  <input
                    type="tel"
                    required
                    value={leadPhone}
                    onChange={(e) => setLeadPhone(e.target.value)}
                    placeholder="(11) 99999-9999"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/18 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                  />
                </div>

                {errorMsg && (
                  <p className="text-xs text-red-700 bg-red-50 border border-red-200 rounded-xl p-2.5">
                    {errorMsg}
                  </p>
                )}

                <button
                  type="submit"
                  disabled={isSimulating}
                  className="w-full py-4 px-6 rounded-full bg-[#111113] hover:bg-[#261810] text-[#C7A96F] border border-[#C7A96F]/50 text-xs font-bold inline-flex items-center justify-center gap-2 shadow-lg transition-all cursor-pointer"
                >
                  <Play className="w-4 h-4 fill-current" />
                  {isSimulating
                    ? "Calculando retenção, timing e alcance..."
                    : "Simular Views e Impacto do Meu Roteiro"}
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-5 animate-fade-in-up">
              {/* Resultado Principal de Dopamina */}
              <div className="p-5 rounded-3xl bg-[#111113] text-[#FAF8F4] border-2 border-[#C7A96F] shadow-xl space-y-4">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#C7A96F] font-bold">
                    ESTIMATIVA DE ALCANCE · {niche.toUpperCase()}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-[#C7A96F] text-[#090909] font-mono text-[10px] font-bold">
                    Nota {result.overall_score}/100
                  </span>
                </div>

                <div>
                  <div className="font-mono text-[10px] uppercase text-[#FAF8F4]/70">
                    Potencial Estimado de Alcance com esta Estrutura
                  </div>
                  <div className="font-mono text-3xl sm:text-4xl font-bold text-[#C7A96F] tracking-tight mt-0.5">
                    {result.projected_views_min.toLocaleString("pt-BR")} a{" "}
                    {result.projected_views_max.toLocaleString("pt-BR")} views
                  </div>
                  <div className="text-[11px] text-emerald-400 font-semibold mt-1">
                    +{result.growth_multiplier}x acima de um post comum sem estrutura (~
                    {result.baseline_without_mz_views.toLocaleString("pt-BR")} views)
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-2 pt-2 border-t border-[#FAF8F4]/12 text-center">
                  <div className="p-2.5 rounded-xl bg-[#1C1C20]">
                    <div className="flex items-center justify-center gap-1 text-[10px] text-[#FAF8F4]/70 font-mono">
                      <Heart className="w-3 h-3 text-[#C7A96F]" /> Curtidas/Salvos
                    </div>
                    <div className="font-mono text-sm font-bold text-[#FAF8F4] mt-0.5">
                      {(result.projected_likes + result.projected_saves).toLocaleString("pt-BR")}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-[#1C1C20]">
                    <div className="flex items-center justify-center gap-1 text-[10px] text-[#FAF8F4]/70 font-mono">
                      <MessageCircle className="w-3 h-3 text-[#C7A96F]" /> Comentários
                    </div>
                    <div className="font-mono text-sm font-bold text-[#FAF8F4] mt-0.5">
                      {result.projected_comments.toLocaleString("pt-BR")}
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-[#1C1C20]">
                    <div className="flex items-center justify-center gap-1 text-[10px] text-[#FAF8F4]/70 font-mono">
                      <Users className="w-3 h-3 text-[#C7A96F]" /> No Direct/Whats
                    </div>
                    <div className="font-mono text-sm font-bold text-emerald-400 mt-0.5">
                      {result.projected_qualified_dms} leads
                    </div>
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-[#C7A96F]/15 border border-[#C7A96F]/35 text-xs text-[#FAF8F4]">
                  <strong className="text-[#C7A96F]">Impacto comercial estimado:</strong> este único
                  vídeo tem potencial para abrir conversas que geram{" "}
                  <strong>{result.projected_new_clients_range}</strong> no seu negócio.
                </div>
              </div>

              {/* Os 6 Eixos Medidos */}
              <div className="space-y-2.5">
                <div className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-bold">
                  DIAGNÓSTICO DOS 6 EIXOS DO SEU ROTEIRO:
                </div>
                {result.axes.map((axis) => (
                  <div
                    key={axis.id}
                    className="p-3 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5"
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-bold text-[#261810]">{axis.label}</span>
                      <span className="font-mono font-bold text-[#8A6832]">{axis.score}/100</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-[#F3EFE6] overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#8A6832] to-[#C7A96F]"
                        style={{ width: `${axis.score}%` }}
                      />
                    </div>
                    <div className="flex items-center justify-between text-[10px] text-[#6E5D4F]">
                      <span>{axis.diagnosis}</span>
                      <span className="font-mono shrink-0 ml-2">{axis.benchmark}</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="space-y-2 pt-1">
                <a
                  href="#planos"
                  className="w-full py-4 px-6 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 shadow-md transition-all"
                >
                  Ter o Marco Zero Criando Meu Calendário Assim
                  <ArrowRight className="w-4 h-4" />
                </a>
                <button
                  type="button"
                  onClick={() => setResult(null)}
                  className="w-full py-2 text-[11px] font-semibold text-[#6E5D4F] hover:text-[#261810] underline cursor-pointer"
                >
                  Editar meu roteiro e simular novamente
                </button>
              </div>
            </div>
          )}
        </div>
      </form>
    </div>
  );
}
