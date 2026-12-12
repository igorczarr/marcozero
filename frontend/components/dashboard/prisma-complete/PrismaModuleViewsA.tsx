"use client";

import React from "react";
import { Award, ExternalLink, Globe2, MessageSquareQuote, Users } from "lucide-react";
import { Panel } from "@/components/dashboard/marco-zero/ui";
import type { PrismaCompleteModulesPayload } from "./types";

function renderItemText(item: Record<string, any> | string): string {
  if (typeof item === "string") return item;
  return (
    item.title ||
    item.name ||
    item.segment_name ||
    item.term ||
    item.objection ||
    item.hook ||
    item.angle ||
    JSON.stringify(item)
  );
}

export function Module1VoiceView({
  m1,
}: {
  m1: PrismaCompleteModulesPayload["modules"]["m1_voice_and_persona"];
}) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5 mb-2">
            <Users className="w-3.5 h-3.5" /> Gargalo Comercial &amp; JTBD
          </span>
          <p className="text-sm font-semibold text-[var(--mz-text)] leading-relaxed">
            {m1.commercial_bottleneck || "Gargalo mapeado a partir do briefing e sinais públicos."}
          </p>
          {m1.jtbd_summary && (
            <p className="text-xs text-[var(--mz-muted)] mt-2 leading-relaxed">{m1.jtbd_summary}</p>
          )}
        </Panel>

        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-2">
            Segmentos &amp; Léxico Real
          </span>
          <div className="flex flex-wrap gap-1.5">
            {m1.segments.slice(0, 6).map((seg, i) => (
              <span
                key={i}
                className="px-2.5 py-1 rounded-lg bg-[#131E34] text-[#EFEBE0] text-xs font-semibold"
              >
                {renderItemText(seg)}
              </span>
            ))}
            {m1.lexicon.slice(0, 8).map((lex, i) => (
              <span
                key={`lex-${i}`}
                className="px-2.5 py-1 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              >
                {renderItemText(lex)}
              </span>
            ))}
          </div>
        </Panel>
      </div>

      <Panel variant="default">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5 mb-3">
          <MessageSquareQuote className="w-3.5 h-3.5" /> Vozes Orgânicas Reais [E0xx]
        </span>
        {m1.voice_quotes.length === 0 ? (
          <p className="text-xs text-[var(--mz-muted)]">
            Nenhuma citação orgânica indexada neste estudo ainda.
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {m1.voice_quotes.map((q, idx) => (
              <div
                key={`${q.code}-${idx}`}
                className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[#C7A86F] space-y-1.5"
              >
                <div className="flex items-center justify-between text-[10px] font-mono font-bold text-[#131E34]">
                  <span>
                    [{q.code}] · {q.platform}
                  </span>
                  {q.source_url && (
                    <a
                      href={q.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-[var(--mz-gold-text)] hover:underline"
                    >
                      Fonte <ExternalLink className="w-2.5 h-2.5" />
                    </a>
                  )}
                </div>
                <p className="text-xs italic text-[var(--mz-text)] leading-relaxed">
                  &ldquo;{q.quote}&rdquo;
                </p>
              </div>
            ))}
          </div>
        )}
      </Panel>
    </div>
  );
}

export function Module2CompetitionView({
  m2,
}: {
  m2: PrismaCompleteModulesPayload["modules"]["m2_competition_and_ads"];
}) {
  const ig = m2.client_instagram || {};
  const adsCount = Number(m2.meta_ads?.total_ads || 0);
  const errc = m2.errc_matrix || {};

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-1">
            Instagram Auditado
          </span>
          <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
            {ig.handle || (ig.clean_handle ? `@${ig.clean_handle}` : "Aguardando sync")}
          </p>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            {ig.followers ? `${Number(ig.followers).toLocaleString("pt-BR")} seguidores` : "Sincronize no Início"}
          </p>
        </Panel>

        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-1">
            Biblioteca de Anúncios Meta
          </span>
          <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
            {adsCount} anúncio(s)
          </p>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            Criativos e promessas analisados no subnicho
          </p>
        </Panel>

        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1 mb-1">
            <Globe2 className="w-3.5 h-3.5" /> Espaços Vazios (Blue Ocean)
          </span>
          <p className="text-xs text-[var(--mz-text)] leading-relaxed">
            {m2.white_spaces.length > 0
              ? m2.white_spaces.slice(0, 3).map(renderItemText).join(" · ")
              : "Diferenciação estruturada a partir das falhas de concorrentes."}
          </p>
        </Panel>
      </div>

      <Panel variant="default">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-3">
          Concorrentes &amp; Matriz ERRC
        </span>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            {m2.competitors.length === 0 ? (
              <p className="text-xs text-[var(--mz-muted)]">Sem concorrentes listados.</p>
            ) : (
              m2.competitors.slice(0, 5).map((comp, i) => (
                <div
                  key={i}
                  className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                >
                  <strong>{renderItemText(comp)}</strong>
                </div>
              ))
            )}
          </div>
          <div className="grid grid-cols-2 gap-2.5 text-xs">
            {["eliminar", "reduzir", "elevar", "criar"].map((q) => {
              const vals = Array.isArray(errc[q]) ? errc[q] : [];
              return (
                <div
                  key={q}
                  className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]"
                >
                  <span className="font-mono text-[9.5px] font-bold uppercase text-[#3E2B1D] block mb-1">
                    {q}
                  </span>
                  <p className="text-[11px] text-[var(--mz-text)]">
                    {vals.length > 0 ? vals.slice(0, 2).map(renderItemText).join("; ") : "—"}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </Panel>
    </div>
  );
}

export function Module3PositioningView({
  m3,
}: {
  m3: PrismaCompleteModulesPayload["modules"]["m3_positioning_and_offer"];
}) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5 mb-2">
            <Award className="w-3.5 h-3.5" /> Big Idea Central
          </span>
          <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
            {m3.big_idea || "Tese central em consolidação."}
          </p>
        </Panel>
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-2">
            Mecanismo Único &amp; Direito de Vencer
          </span>
          <p className="text-sm text-[var(--mz-text)] leading-relaxed">
            {m3.unique_mechanism || "Diferencial proprietário vinculado às evidências."}
          </p>
        </Panel>
      </div>

      {m3.positioning_options.length > 0 && (
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-3">
            Rotas de Posicionamento Avaliadas
          </span>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {m3.positioning_options.map((opt, i) => (
              <div
                key={i}
                className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1"
              >
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  {opt.name || `Rota ${i + 1}`}
                </h4>
                <p className="text-xs text-[var(--mz-muted)]">{opt.thesis || opt.right_to_win || ""}</p>
              </div>
            ))}
          </div>
        </Panel>
      )}
    </div>
  );
}
