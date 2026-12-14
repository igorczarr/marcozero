"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Compass,
  Users,
  TrendingUp,
  FileText,
  Calendar,
  Lock,
  CheckCircle2,
  ExternalLink,
  Download,
  ArrowRight,
  ShieldCheck,
  Check,
  Layers,
  Search,
  MessageSquare,
  AlertCircle,
  RefreshCw,
} from "lucide-react";
import Link from "next/link";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "@/components/dashboard/marco-zero/api";

interface RecommendedMission {
  code: string;
  title: string;
  step_action: string;
}

interface EvidenceData {
  sources: string[];
  sample_quotes?: string[];
  search_signals?: string[];
}

interface PillarData {
  slug: string;
  volume: number;
  title: string;
  subtitle: string;
  summary: string;
  drip_day: number;
  is_unlocked: boolean;
  unlock_date: string | null;
  days_remaining: number;
  is_reviewed: boolean;
  executive_points: string[];
  evidence: EvidenceData | null;
  details: any | null;
  recommended_missions: RecommendedMission[];
}

interface MapData {
  tenant_id: number;
  project_name: string;
  map_status: string;
  summary: string;
  version: number;
  total_pillars: number;
  unlocked_count: number;
  reviewed_count: number;
  pillars: PillarData[];
  sources_meta: {
    niche: string;
    comments_analyzed_count: number;
    search_signals_count: number;
    competitors_evaluated_count: number;
    confidence_score: number;
    last_sync: string;
  };
  pdf_download_url: string;
}

const PILLAR_ICONS: Record<string, any> = {
  persona: Users,
  branding: Compass,
  mercado: TrendingUp,
  copywriting: FileText,
  editorial: Calendar
};

export default function MapaEstrategicoPage() {
  const { activeTenantId } = useActiveClient();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<MapData | null>(null);
  const [selectedSlug, setSelectedSlug] = useState<string>("persona");
  const [reviewing, setReviewing] = useState(false);
  const [reviewSuccessMsg, setReviewSuccessMsg] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  const tenantQs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";

  const loadMap = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const json = await apiFetch<MapData>(`/api/central/map${tenantQs}`);
      setData(json);
    } catch (err: any) {
      setData(null);
      setError(err?.message || "Não foi possível carregar o mapa estratégico.");
    } finally {
      setLoading(false);
    }
  }, [tenantQs]);

  useEffect(() => {
    loadMap();
  }, [loadMap]);

  const handleReviewPillar = async (slug: string) => {
    setReviewing(true);
    setError(null);
    try {
      await apiFetch(`/api/central/map/review/${slug}${tenantQs}`, {
        method: "POST",
      });
      setReviewSuccessMsg(true);
      setTimeout(() => setReviewSuccessMsg(false), 3000);
      await loadMap();
    } catch (err: any) {
      setError(err?.message || "Erro ao registrar revisão do pilar.");
    } finally {
      setReviewing(false);
    }
  };

  if (loading) {
    return (
      <div className="flex h-[60vh] flex-col items-center justify-center gap-3">
        <div className="w-12 h-12 border-4 border-[#3E2B1D]/20 border-t-[#6E5020] rounded-full animate-spin" />
        <p className="text-xs text-[var(--mz-muted)]">Carregando mapa estratégico...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-2xl mx-auto py-12 px-4">
        <div className="mz-stage p-8 text-center space-y-4">
          <AlertCircle className="w-8 h-8 text-red-700 mx-auto" />
          <h2 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)]">
            Não foi possível carregar o Mapa Estratégico
          </h2>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)]">
            {error || "Nenhum dado estratégico disponível para este workspace."}
          </p>
          <button
            type="button"
            onClick={loadMap}
            className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
            Tentar novamente
          </button>
        </div>
      </div>
    );
  }

  const currentPillar = data.pillars.find((p) => p.slug === selectedSlug) || data.pillars[0];
  const IconComponent = PILLAR_ICONS[currentPillar.slug] || Compass;

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      {/* Top Header */}
      <div className="border-b border-white/5 pb-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-xs font-semibold uppercase tracking-widest text-[#C5A059]">
              <span>Mapa Estratégico</span>
              <span>·</span>
              <span>5 Volumes</span>
            </span>
            <span className="text-xs text-[#9CA3AF] bg-[#162032] px-2.5 py-1 rounded-full border border-white/5 font-mono">
              {data.reviewed_count} de {data.total_pillars} pilares revisados
            </span>
          </div>

          <h1 className="text-3xl font-playfair font-bold text-white tracking-tight flex items-center gap-3">
            <Compass className="w-8 h-8 text-[#C5A059]" />
            Meu Mapa Estratégico
          </h1>
          <p className="text-[#9CA3AF] text-sm max-w-2xl mt-1">
            Menos conteúdo para consumir; mais valor aplicado ao negócio. Os cinco volumes fundamentais que orientam o posicionamento da sua marca e alimentam suas missões diárias.
          </p>
        </div>

        {/* Action: Export PDF */}
        <div className="flex items-center gap-3">
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 bg-[#162032] border border-white/10 hover:border-white/20 text-[#F8FAFC] px-4 py-2.5 rounded-xl text-xs font-semibold transition-all"
          >
            Ir para Missões em Hoje <ArrowRight className="w-4 h-4 text-[#C5A059]" />
          </Link>
        </div>
      </div>

      {/* Drip-Feed Progress & Pillar Navigation */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {data.pillars.map((pillar) => {
          const PIcon = PILLAR_ICONS[pillar.slug] || Compass;
          const isSelected = pillar.slug === selectedSlug;

          return (
            <button
              key={pillar.slug}
              onClick={() => setSelectedSlug(pillar.slug)}
              className={`p-4 rounded-2xl border text-left transition-all relative overflow-hidden flex flex-col justify-between ${
                isSelected
                  ? "bg-[#162032] border-[#C5A059] shadow-lg shadow-[#C5A059]/10"
                  : pillar.is_unlocked
                  ? "bg-[#0B101E] border-white/5 hover:border-white/20 text-neutral-300"
                  : "bg-[#080C16]/60 border-white/5 opacity-60 text-neutral-500"
              }`}
            >
              <div className="flex items-center justify-between mb-3 w-full">
                <div
                  className={`w-9 h-9 rounded-xl flex items-center justify-center ${
                    isSelected
                      ? "bg-[#C5A059] text-[#050811]"
                      : pillar.is_unlocked
                      ? "bg-[#162032] text-[#C5A059]"
                      : "bg-black/30 text-neutral-600"
                  }`}
                >
                  <PIcon className="w-4 h-4" />
                </div>

                {pillar.is_reviewed ? (
                  <span className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs">
                    <Check className="w-3 h-3" />
                  </span>
                ) : !pillar.is_unlocked ? (
                  <span className="w-5 h-5 rounded-full bg-neutral-800 text-neutral-500 flex items-center justify-center text-xs">
                    <Lock className="w-3 h-3" />
                  </span>
                ) : null}
              </div>

              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-[#C5A059] block mb-0.5">
                  Volume {pillar.volume}
                </span>
                <h4 className="text-xs font-bold text-white truncate">{pillar.title.split("&")[0]}</h4>
                <p className="text-[11px] text-neutral-400 mt-0.5 line-clamp-1">
                  {pillar.is_unlocked
                    ? pillar.is_reviewed
                      ? "Revisado"
                      : "Disponível"
                    : `Libera em ${pillar.days_remaining}d`}
                </p>
              </div>
            </button>
          );
        })}
      </div>

      {/* Selected Pillar Content View */}
      {!currentPillar.is_unlocked ? (
        /* Locked Pillar Drip Feed Card */
        <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-10 text-center max-w-xl mx-auto space-y-4 my-8 shadow-xl">
          <div className="w-16 h-16 rounded-2xl bg-[#162032] text-neutral-400 flex items-center justify-center mx-auto">
            <Lock className="w-8 h-8 text-[#C5A059]" />
          </div>
          <h3 className="text-xl font-bold font-playfair text-white">
            Volume {currentPillar.volume}: {currentPillar.title}
          </h3>
          <p className="text-sm text-[#9CA3AF] leading-relaxed">
            Este volume faz parte do cronograma progressivo de aplicação (Drip-Feed). Ele será liberado automaticamente em aproximadamente{" "}
            <strong className="text-white">{currentPillar.days_remaining} dias</strong> para evitar sobrecarga e garantir que as missões fundamentais anteriores estejam em prática.
          </p>
          <div className="pt-2">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 bg-[#C5A059] text-[#050811] px-5 py-2.5 rounded-xl font-bold text-xs hover:brightness-110 shadow-lg shadow-[#C5A059]/20"
            >
              Focar nas Missões de Hoje <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      ) : (
        /* Unlocked Pillar Details View */
        <div className="space-y-8">
          {/* Executive Synthesis Card: "Para onde olhar agora" */}
          <div className="bg-[#0B101E] border border-[#C5A059]/30 rounded-2xl p-6 sm:p-8 space-y-6 shadow-xl shadow-[#C5A059]/5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/5 pb-4">
              <div>
                <span className="text-xs uppercase tracking-wider font-bold text-[#C5A059] block mb-1">
                  Volume {currentPillar.volume} · {currentPillar.subtitle}
                </span>
                <h2 className="text-2xl font-playfair font-bold text-white flex items-center gap-3">
                  <IconComponent className="w-6 h-6 text-[#C5A059]" />
                  {currentPillar.title}
                </h2>
              </div>

              {/* Review status button */}
              <div className="flex items-center gap-3">
                {currentPillar.is_reviewed ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold">
                    <CheckCircle2 className="w-4 h-4" /> Revisado pelo Negócio
                  </span>
                ) : (
                  <button
                    onClick={() => handleReviewPillar(currentPillar.slug)}
                    disabled={reviewing}
                    className="inline-flex items-center gap-2 bg-[#162032] border border-white/10 hover:border-[#C5A059] text-white px-4 py-2 rounded-xl text-xs font-semibold transition-all"
                  >
                    <Check className="w-3.5 h-3.5 text-[#C5A059]" />
                    {reviewing ? "Salvando..." : "Marcar como Revisado"}
                  </button>
                )}
                {reviewSuccessMsg && (
                  <span className="text-xs text-emerald-400">Salvo!</span>
                )}
              </div>
            </div>

            {/* Synthesis paragraph */}
            <p className="text-sm text-neutral-300 leading-relaxed max-w-4xl font-sans">
              {currentPillar.summary}
            </p>

            {/* 3 Executive Points */}
            <div className="bg-[#050811] border border-white/5 rounded-xl p-5 space-y-3">
              <span className="text-xs font-bold uppercase tracking-wider text-[#C5A059] block">
                Para onde olhar agora (3 Pontos Decisivos)
              </span>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {currentPillar.executive_points.map((point, idx) => (
                  <div key={idx} className="flex items-start gap-2.5 text-xs text-[#9CA3AF] leading-relaxed">
                    <span className="w-5 h-5 rounded-full bg-[#162032] text-[#C5A059] font-bold flex items-center justify-center shrink-0 text-[11px]">
                      {idx + 1}
                    </span>
                    <span className="pt-0.5">{point}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Evidence and Non-Inference Card */}
          {currentPillar.evidence && (
            <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 sm:p-8 space-y-4">
              <div className="flex items-center justify-between border-b border-white/5 pb-3">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-[#C5A059]" />
                  <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                    Sinais Reais e Fontes Observadas
                  </h3>
                </div>
                <span className="text-xs text-[#9CA3AF]">
                  Princípio Orion: <strong className="text-white">Zero Inferência sem Fonte</strong>
                </span>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                {currentPillar.evidence.sources.map((src, i) => (
                  <span
                    key={i}
                    className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-[#050811] border border-white/10 text-xs text-neutral-300 font-mono"
                  >
                    <Search className="w-3 h-3 text-[#C5A059]" />
                    {src}
                  </span>
                ))}
              </div>

              {currentPillar.evidence.sample_quotes && currentPillar.evidence.sample_quotes.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                  {currentPillar.evidence.sample_quotes.map((q, idx) => (
                    <div key={idx} className="bg-[#050811] p-3 rounded-xl border border-white/5 text-xs text-[#9CA3AF] italic flex items-start gap-2">
                      <MessageSquare className="w-4 h-4 text-[#C5A059] shrink-0 mt-0.5" />
                      <span>{q}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Structured Deep-Dive Details */}
          {currentPillar.details && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Persona Specific */}
              {currentPillar.slug === "persona" && (
                <>
                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Dores Mais Agudas Observadas
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.core_pains?.map((p: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-red-400 mt-0.5">•</span>
                          <span>{p}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Desejos Imediatos de Alívio
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.immediate_desires?.map((d: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-emerald-400 mt-0.5">•</span>
                          <span>{d}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </>
              )}

              {/* Branding Specific */}
              {currentPillar.slug === "branding" && (
                <>
                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Atributos que Reforçam Autoridade
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.reinforced_attributes?.map((a: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-emerald-400 mt-0.5">✓</span>
                          <span>{a}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-red-400">
                      Atributos que Enfraquecem o Posicionamento
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.weakening_attributes?.map((a: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-red-400 mt-0.5">✕</span>
                          <span>{a}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </>
              )}

              {/* Mercado Specific */}
              {currentPillar.slug === "mercado" && (
                <>
                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Ladrões de Atenção da Audiência
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.attention_thieves?.map((t: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-amber-400 mt-0.5">⚠</span>
                          <span>{t}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-emerald-400">
                      Brechas Reais de Diferenciação
                    </h4>
                    <ul className="space-y-2 text-xs text-[#9CA3AF]">
                      {currentPillar.details.differentiation_gaps?.map((g: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-emerald-400 mt-0.5">★</span>
                          <span>{g}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </>
              )}

              {/* Copywriting Specific */}
              {currentPillar.slug === "copywriting" && (
                <>
                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Mecanismo Único Identificado
                    </h4>
                    <p className="text-xs text-white bg-[#050811] p-3 rounded-xl border border-white/5 leading-relaxed">
                      {currentPillar.details.unique_mechanism}
                    </p>
                  </div>

                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      Matriz de Quebra de Objeções
                    </h4>
                    <div className="space-y-2.5">
                      {currentPillar.details.objection_matrix?.map((obj: any, idx: number) => (
                        <div key={idx} className="bg-[#050811] p-3 rounded-xl border border-white/5 text-xs space-y-1">
                          <strong className="text-red-300 block">Objeção: {obj.objection}</strong>
                          <p className="text-neutral-400 text-[11px]">{obj.script}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}

              {/* Editorial Specific */}
              {currentPillar.slug === "editorial" && (
                <>
                  <div className="bg-[#0B101E] border border-white/5 rounded-2xl p-6 space-y-3 col-span-2">
                    <h4 className="text-sm font-bold text-white uppercase tracking-wider text-[#C5A059]">
                      4 Territórios de Conteúdo Recomendados
                    </h4>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      {currentPillar.details.content_territories?.map((terr: any, idx: number) => (
                        <div key={idx} className="bg-[#050811] p-3.5 rounded-xl border border-white/5 text-xs space-y-1">
                          <strong className="text-white block">{terr.name}</strong>
                          <p className="text-neutral-400 text-[11px]">{terr.description}</p>
                          <span className="text-[10px] text-[#C5A059] block pt-1">Exemplo: {terr.example}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </div>
          )}

          {/* Action Bridge Card: "Aplicar este Pilar na Prática" */}
          <div className="bg-gradient-to-r from-[#162032] to-[#0B101E] border border-white/10 rounded-2xl p-6 sm:p-8 flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="space-y-1 text-center md:text-left">
              <span className="text-xs uppercase tracking-wider font-bold text-[#C5A059]">
                Aplicação Prática no Negócio
              </span>
              <h3 className="text-xl font-bold text-white">
                Coloque o Volume {currentPillar.volume} em prática agora
              </h3>
              <p className="text-xs text-[#9CA3AF] max-w-xl">
                O estudo só gera valor quando sai do papel. Estas são as missões recomendadas no seu plano de 30 dias vinculadas diretamente a este volume:
              </p>
            </div>

            <div className="flex flex-col sm:flex-row items-center gap-3 w-full md:w-auto">
              {currentPillar.recommended_missions.map((m) => (
                <Link
                  key={m.code}
                  href="/dashboard"
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-[#C5A059] hover:bg-[#D6B570] text-[#050811] px-4 py-2.5 rounded-xl font-bold text-xs shadow-lg shadow-[#C5A059]/20 transition-all whitespace-nowrap"
                >
                  {m.title} <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
