"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  Check,
  CheckCircle2,
  Copy,
  ExternalLink,
  MessageSquare,
  Radar,
  ShieldCheck,
  Compass,
  UserSearch,
} from "lucide-react";

export interface StrategicXRayData {
  version?: string;
  generated_by?: string;
  generated_at?: string;
  persona_evidence: {
    verified: boolean;
    sources: string[];
    pain_point: string;
    false_belief: string;
    quotes: Array<{ platform: string; text: string; url?: string }>;
  };
  radar_signal: {
    verified: boolean;
    source_name: string;
    title: string;
    url?: string;
    pillar?: string;
  };
  swipe_blueprint: {
    id: string;
    title: string;
    author: string;
    category: string;
    framework: string;
    big_idea?: string;
    unique_mechanism?: string;
    cialdini_lever: string;
    schwartz_stage: string;
  };
  execution_guide: {
    model: string;
    author_slots: string[];
    why_this_works: string;
    conversion_cta_keyword: string;
    dm_opening_script: string;
  };
  stepps: {
    score: number;
    passed_quality_gate: boolean;
    has_author_slot: boolean;
    ai_slop_flags: string[];
    word_count: number;
    breakdown: Array<{ id: string; label: string; value: number }>;
    rewrite_suggestions: string[];
  };
  style_memory_applied: {
    learned_edits_count: number;
    preferred_terms: string[];
    avoided_terms: string[];
    voice_notes: string;
  };
  social_proof_injected?: {
    id: string;
    title: string;
    objection_tag: string;
    objection_label: string;
    lgpd_consent: string;
    quote: string;
  } | null;
}

export function StrategicXRayPanel({ xray }: { xray: StrategicXRayData }) {
  const [copiedDm, setCopiedDm] = useState(false);

  const handleCopyDm = () => {
    if (!xray.execution_guide?.dm_opening_script) return;
    navigator.clipboard.writeText(xray.execution_guide.dm_opening_script);
    setCopiedDm(true);
    setTimeout(() => setCopiedDm(false), 1800);
  };

  return (
    <div className="rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] p-5 sm:p-6 space-y-5 shadow-sm">
      {/* Cabeçalho do Raio-X + Score STEPPS */}
      <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-[var(--mz-rule)]">
        <div>
          <div className="inline-flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
            <Compass className="w-3.5 h-3.5" />
            RAIO-X ESTRATÉGICO · TRIANGULAÇÃO MARCO ZERO
          </div>
          <p className="text-xs text-[var(--mz-muted)] mt-0.5">
            {xray.execution_guide.why_this_works}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <span
            className={`px-2.5 py-1 rounded-full font-mono text-[10px] font-semibold border ${
              xray.stepps.passed_quality_gate
                ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] border-[#C7A96F]/40"
                : "bg-amber-500/10 text-amber-700 border-amber-500/30"
            }`}
          >
            {xray.stepps.passed_quality_gate ? "QUALITY GATE APROVADO" : "REVISÃO SUGERIDA"}
          </span>
          <div className="text-right">
            <div className="font-mono text-2xl font-semibold text-[var(--mz-text-strong)] leading-none">
              {xray.stepps.score}
              <span className="text-xs text-[var(--mz-muted)]">/100</span>
            </div>
            <div className="font-mono text-[9px] uppercase tracking-widest text-[var(--mz-gold-text)] mt-0.5">
              SCORE STEPPS
            </div>
          </div>
        </div>
      </div>

      {/* 3 Pilares da Triangulação */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* 1. Persona VoC */}
        <div className="p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-text)]">
              <UserSearch className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              1. Persona (VoC)
            </span>
            <span className="font-mono text-[9px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)]">
              {xray.persona_evidence.verified ? "VoC Verificado" : "Briefing"}
            </span>
          </div>
          <p className="text-xs font-medium text-[var(--mz-text)] leading-snug">
            Dor: {xray.persona_evidence.pain_point}
          </p>
          {xray.persona_evidence.quotes?.[0] ? (
            <p className="text-[11px] italic text-[var(--mz-muted)] leading-relaxed">
              “{xray.persona_evidence.quotes[0].text}” —{" "}
              <span className="not-italic font-mono text-[10px] text-[var(--mz-gold-text)]">
                {xray.persona_evidence.quotes[0].platform}
              </span>
            </p>
          ) : (
            <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
              Falsa crença combatida: {xray.persona_evidence.false_belief}
            </p>
          )}
        </div>

        {/* 2. Radar Vivo */}
        <div className="p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-text)]">
              <Radar className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              2. Radar Vivo
            </span>
            <span className="font-mono text-[9px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)]">
              {xray.radar_signal.verified ? "Sinal Real" : "Sem Sinal"}
            </span>
          </div>
          <p className="text-[11px] font-mono text-[var(--mz-gold-text)]">
            {xray.radar_signal.source_name}
          </p>
          <p className="text-xs text-[var(--mz-text)] leading-snug">
            {xray.radar_signal.title || "Sincronize o Radar Vivo para ancorar no timing do dia."}
          </p>
          {xray.radar_signal.url && (
            <a
              href={xray.radar_signal.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 font-mono text-[10px] text-[var(--mz-gold-text)] hover:underline"
            >
              Verificar fonte original <ExternalLink className="w-3 h-3" />
            </a>
          )}
        </div>

        {/* 3. Molde do Swipe File */}
        <div className="p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-text)]">
              <BookOpen className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              3. Swipe File
            </span>
            <span className="font-mono text-[9px] px-2 py-0.5 rounded bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)]">
              {xray.swipe_blueprint.category}
            </span>
          </div>
          <p className="text-xs font-bold text-[var(--mz-text-strong)] leading-snug">
            {xray.swipe_blueprint.title}
          </p>
          <div className="space-y-1 text-[11px] text-[var(--mz-muted)]">
            <div className="flex items-center gap-1.5">
              <CheckCircle2 className="w-3 h-3 text-[var(--mz-gold-text)] shrink-0" />
              <span>
                <strong className="text-[var(--mz-text)]">Cialdini:</strong>{" "}
                {xray.swipe_blueprint.cialdini_lever}
              </span>
            </div>
            <div className="flex items-center gap-1.5">
              <CheckCircle2 className="w-3 h-3 text-[var(--mz-gold-text)] shrink-0" />
              <span>
                <strong className="text-[var(--mz-text)]">Schwartz:</strong>{" "}
                {xray.swipe_blueprint.schwartz_stage}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Barras STEPPS + Kit DM/WhatsApp + Style Memory */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 pt-1">
        {/* STEPPS Breakdown */}
        <div className="lg:col-span-6 p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-text)]">
              Diagnóstico STEPPS (Jonah Berger)
            </span>
            <span className="font-mono text-[10px] text-[var(--mz-muted)]">
              {xray.stepps.word_count} palavras
            </span>
          </div>
          <div className="grid grid-cols-2 gap-x-4 gap-y-2">
            {xray.stepps.breakdown.map((b) => (
              <div key={b.id} className="space-y-1">
                <div className="flex items-center justify-between text-[11px]">
                  <span className="text-[var(--mz-muted)]">{b.label}</span>
                  <span className="font-mono font-semibold text-[var(--mz-text)]">{b.value}%</span>
                </div>
                <div className="h-1.5 rounded-full bg-[var(--mz-subtle)] overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#8A6832] to-[#C7A96F]"
                    style={{ width: `${b.value}%` }}
                  />
                </div>
              </div>
            ))}
          </div>

          {xray.stepps.ai_slop_flags.length > 0 && (
            <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/25 flex items-start gap-2 text-[11px] text-amber-800">
              <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
              <span>
                Clichês de IA detectados: {xray.stepps.ai_slop_flags.join(", ")}. Edite antes
                de publicar.
              </span>
            </div>
          )}
        </div>

        {/* Kit de Conversão DM + Style Memory */}
        <div className="lg:col-span-6 p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] flex flex-col justify-between space-y-3">
          <div className="space-y-2">
            <div className="flex items-center justify-between gap-2">
              <span className="inline-flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-text)]">
                <MessageSquare className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                Kit Palavra-Mágica: {xray.execution_guide.conversion_cta_keyword}
              </span>
              {xray.execution_guide.dm_opening_script && (
                <button
                  type="button"
                  onClick={handleCopyDm}
                  className="inline-flex items-center gap-1 font-mono text-[10px] font-semibold text-[var(--mz-gold-text)] hover:underline cursor-pointer"
                >
                  {copiedDm ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                  {copiedDm ? "Script copiado" : "Copiar script DM"}
                </button>
              )}
            </div>
            <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed whitespace-pre-line">
              {xray.execution_guide.dm_opening_script ||
                "Peça pronta para conversão direta via comentário → DM → WhatsApp."}
            </p>
          </div>

          <div className="pt-2.5 border-t border-[var(--mz-rule)] flex items-center justify-between gap-2 text-[11px] text-[var(--mz-muted)]">
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0" />
              <span>
                <strong className="text-[var(--mz-text)]">Style Memory:</strong>{" "}
                {xray.style_memory_applied.voice_notes}
              </span>
            </span>
            <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-text)] shrink-0">
              {xray.style_memory_applied.learned_edits_count} edições
            </span>
          </div>

          {xray.social_proof_injected && (
            <div className="p-3 rounded-xl bg-[var(--mz-gold-soft)]/70 border border-[#C7A96F]/35 text-[11px] space-y-1">
              <div className="font-mono text-[10px] font-semibold uppercase tracking-wider text-[var(--mz-gold-text)]">
                Prova Social Injetada ({xray.social_proof_injected.objection_label} · LGPD:{" "}
                {xray.social_proof_injected.lgpd_consent})
              </div>
              <p className="italic text-[var(--mz-text)] leading-snug">
                “{xray.social_proof_injected.quote}”
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
