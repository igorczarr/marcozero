"use client";

import React from "react";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { ContentScout } from "./ContentScout";

export interface OpportunityItem {
  id: string | number;
  title: string;
  summary?: string;
  angle?: string;
  source?: string;
  category?: string;
  urgency?: "alta" | "media" | "normal" | string;
  viralScore?: number;
  whyItMatters?: string;
  suggestedFormat?: string;
  url?: string;
  newsType?: "materia_jornal" | "seo_adwords" | "tema_quente" | string;
  newsSource?: string;
  seoData?: {
    keyword?: string;
    search_volume?: string;
    growth?: string;
    cpc?: string;
    intent?: string;
    competition?: string;
  };
  audienceDemand?: string;
  editorialAngle?: string;
  contentHook?: string;
}

export interface SwipeReferenceItem {
  id: string;
  title: string;
  category: string;
  hook?: string;
  whyItWorked?: string;
  format?: string;
  sourceUrl?: string;
}

export function MarketRadar({
  onSaveSwipe,
}: {
  opportunities?: OpportunityItem[];
  references?: SwipeReferenceItem[];
  nicheLabel?: string;
  onSaveSwipe?: (item: OpportunityItem) => void;
  compact?: boolean;
}) {
  return (
    <div className="mz-stage p-6 sm:p-7 flex flex-col">
      {/* Cabeçalho */}
      <div className="flex items-start justify-between gap-3 mb-5">
        <div>
          <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1">
            Radar de Mercado
          </span>
          <h2 className="font-abhaya text-2xl sm:text-[28px] font-bold text-[var(--mz-text)] leading-none tracking-tight">
            Oportunidades de Conteúdo
          </h2>
        </div>

        <Link
          href="/dashboard/biblioteca"
          className="mz-btn-secondary inline-flex items-center gap-1 px-3 py-1.5 text-[11px] font-semibold shrink-0"
        >
          <span>Biblioteca</span>
          <ArrowUpRight className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
        </Link>
      </div>

      {/* Scout de Conteúdo (Oportunidades em tempo real) */}
      <ContentScout
        onSave={(s) =>
          onSaveSwipe &&
          onSaveSwipe({
            id: s.id,
            title: s.title,
            summary: s.detail.business_link,
            contentHook: s.detail.hook,
            suggestedFormat: s.format,
            category: s.tag,
            newsSource: s.source.name,
            url: s.source.url || undefined,
          })
        }
      />
    </div>
  );
}
