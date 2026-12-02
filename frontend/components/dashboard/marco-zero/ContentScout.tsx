"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowUpRight,
  Bookmark,
  Check,
  ChevronDown,
  ExternalLink,
  PenTool,
  RefreshCw,
  Radar,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export interface ScoutItem {
  id: string;
  pillar: string;
  kind: string;
  title: string;
  tag: string;
  format: string;
  fit: number;
  matched_terms: string[];
  analytics: { label: string; value: string }[];
  source: {
    name: string;
    url?: string | null;
    published_at?: string | null;
  };
  detail: {
    business_link: string;
    hook: string;
    alt_hooks: string[];
    recommended_format: string;
    template: string;
    script: { step: string; goal: string; guide: string }[];
    caveat: string;
  };
}

interface ScoutPillar {
  id: string;
  label: string;
  tagline: string;
  count: number;
  items: ScoutItem[];
}

interface ScoutSource {
  id: string;
  name: string;
  status: "ok" | "empty" | "error" | "not_connected";
  count: number;
  notice?: string;
}

interface ScoutResponse {
  generated_at: string;
  niche?: string;
  version?: string;
  pillars: ScoutPillar[];
  sources: ScoutSource[];
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export function ContentScout({
  onSave,
  layout = "stack",
}: {
  onSave?: (item: ScoutItem) => void;
  layout?: "stack" | "grid";
}) {
  const [data, setData] = useState<ScoutResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [active, setActive] = useState<string>("seguidores");
  const [openId, setOpenId] = useState<string | null>(null);
  const [saved, setSaved] = useState<Record<string, boolean>>({});

  const load = useCallback(async (refresh = false) => {
    setLoading(true);
    setError(null);
    try {
      const token =
        localStorage.getItem("orion_token") ||
        sessionStorage.getItem("orion_token");
      const res = await fetch(
        `${API_URL}/api/radar/scout${refresh ? "?refresh=true" : ""}`,
        { headers: token ? { Authorization: `Bearer ${token}` } : {} }
      );
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json: ScoutResponse = await res.json();
      setData(json);
      // abre automaticamente o primeiro objetivo que tenha material
      setActive((cur) =>
        json.pillars.find((p) => p.id === cur && p.count > 0)
          ? cur
          : json.pillars.find((p) => p.count > 0)?.id || cur
      );
    } catch (e: any) {
      setError(e?.message || "Falha ao consultar o scout");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const [scripts, setScripts] = useState<Record<string, AiScript>>({});
  const [genState, setGenState] = useState<
    Record<string, "loading" | "error" | undefined>
  >({});
  const [genError, setGenError] = useState<Record<string, string>>({});

  const generate = async (item: ScoutItem, regenerate = false) => {
    setGenState((p) => ({ ...p, [item.id]: "loading" }));
    try {
      const token =
        localStorage.getItem("orion_token") ||
        sessionStorage.getItem("orion_token");
      let hint: any = undefined;
      try {
        hint = JSON.parse(
          localStorage.getItem("marco_zero_business_profile_v2") || "null"
        );
      } catch {
        /* briefing local é opcional */
      }
      const res = await fetch(`${API_URL}/api/radar/scout/script`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ item, client_hint: hint, regenerate }),
      });
      if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.detail || `HTTP ${res.status}`);
      }
      const json: AiScript = await res.json();
      setScripts((p) => ({ ...p, [item.id]: json }));
      setGenState((p) => ({ ...p, [item.id]: undefined }));
    } catch (e: any) {
      setGenError((p) => ({ ...p, [item.id]: e?.message || "Falha" }));
      setGenState((p) => ({ ...p, [item.id]: "error" }));
    }
  };

  const pillar = data?.pillars.find((p) => p.id === active);
  const offline = data?.sources.filter(
    (s) => s.status === "error" || s.status === "not_connected"
  );

  return (
    <div>
      {/* Objetivos */}
      <div className="flex items-center gap-1.5 mb-4 overflow-x-auto pb-1 scrollbar-none text-[11px] font-semibold">
        {(data?.pillars || []).map((p) => (
          <button
            key={p.id}
            type="button"
            onClick={() => {
              setActive(p.id);
              setOpenId(null);
            }}
            className={`px-3 py-1.5 rounded-full whitespace-nowrap transition-all cursor-pointer ${
              active === p.id
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs font-bold"
                : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            {p.label}
            <span className="ml-1 opacity-60 tabular-nums">{p.count}</span>
          </button>
        ))}
      </div>

      {pillar && (
        <div className="flex items-start justify-between gap-3 mb-3">
          <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
            {pillar.tagline}
          </p>
          <button
            type="button"
            onClick={() => load(true)}
            disabled={loading}
            title="Atualizar oportunidades"
            className="shrink-0 p-1.5 rounded-full text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      )}

      {loading && !data && (
        <div className="py-10 text-center text-xs text-[var(--mz-muted)]">
          Buscando oportunidades no nicho…
        </div>
      )}

      {error && !data && (
        <div className="py-8 px-4 text-center rounded-2xl bg-[var(--mz-subtle)]">
          <Radar className="w-6 h-6 text-[var(--mz-gold-text)] mx-auto mb-2" />
          <p className="text-xs text-[var(--mz-muted)]">
            Não foi possível consultar as fontes ({error}).
          </p>
          <button
            onClick={() => load(true)}
            className="mz-btn-secondary px-4 py-2 text-xs font-bold mt-3 cursor-pointer"
          >
            Tentar novamente
          </button>
        </div>
      )}

      {pillar && pillar.items.length === 0 && (
        <div className="py-8 px-4 text-center rounded-2xl bg-[var(--mz-subtle)] text-xs text-[var(--mz-muted)]">
          Nenhum material encontrado no momento para este objetivo. Tente atualizar
          mais tarde.
        </div>
      )}

      {/* Lista ou Grade de Itens Ordenados do Mais Recente */}
      <div
        className={
          layout === "grid"
            ? "grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-4 items-start"
            : "space-y-2 max-h-[680px] overflow-y-auto custom-scrollbar -mx-1 px-1"
        }
      >
        {pillar?.items.map((item) => {
          const open = openId === item.id;
          return (
            <article
              key={item.id}
              className="rounded-2xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] overflow-hidden"
            >
              <button
                type="button"
                onClick={() => setOpenId(open ? null : item.id)}
                className="w-full text-left p-4 cursor-pointer mz-row-hover"
                aria-expanded={open}
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] text-[10px] font-bold uppercase tracking-[0.12em]">
                      {item.tag}
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-muted)] text-[10px] font-bold uppercase tracking-[0.12em]">
                      {item.format}
                    </span>
                  </div>
                  <ChevronDown
                    className={`w-4 h-4 text-[var(--mz-muted)] transition-transform ${
                      open ? "rotate-180" : ""
                    }`}
                  />
                </div>
                <h3 className="font-abhaya text-[18px] font-bold text-[var(--mz-text)] leading-snug">
                  {item.title}
                </h3>
                <dl className="mt-3 grid grid-cols-2 gap-x-3 gap-y-2">
                  {item.analytics.map((a) => (
                    <div key={a.label} className="min-w-0">
                      <dt className="text-[9px] font-bold uppercase tracking-[0.12em] text-[var(--mz-muted)]">
                        {a.label}
                      </dt>
                      <dd className="text-[12px] font-semibold text-[var(--mz-text)] truncate">
                        {a.value}
                      </dd>
                    </div>
                  ))}
                </dl>
              </button>

              <AnimatePresence initial={false}>
                {open && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.22 }}
                    className="overflow-hidden"
                  >
                    <div className="px-4 pb-4 pt-1 space-y-4 border-t border-[var(--mz-rule-subtle)]">
                      <Block label="Conexão com o seu negócio">
                        {item.detail.business_link}
                      </Block>

                      <Block label="Gancho recomendado">
                        <span className="italic">“{item.detail.hook}”</span>
                        {item.detail.alt_hooks.map((h) => (
                          <span
                            key={h}
                            className="block mt-1 text-[var(--mz-muted)] italic"
                          >
                            “{h}”
                          </span>
                        ))}
                      </Block>

                      <Block label="Formato e template">
                        <strong>{item.detail.recommended_format}</strong> ·{" "}
                        {item.detail.template}
                      </Block>

                      <div className="pt-1">
                        {!scripts[item.id] ? (
                          <>
                            <button
                              type="button"
                              disabled={genState[item.id] === "loading"}
                              onClick={() => generate(item)}
                              className="mz-btn-primary inline-flex items-center gap-1.5 px-4 py-2 text-xs font-bold cursor-pointer disabled:opacity-60"
                            >
                              <Radar className="w-3.5 h-3.5" />
                              {genState[item.id] === "loading"
                                ? "Moldando roteiro com seus dados e o Swipe File…"
                                : "Gerar sugestão de roteiro"}
                            </button>
                            {genState[item.id] === "error" && (
                              <p className="text-[11px] text-red-500 mt-1.5">
                                {genError[item.id]} — tente novamente.
                              </p>
                            )}
                          </>
                        ) : (
                          <AiScriptView
                            s={scripts[item.id]}
                            busy={genState[item.id] === "loading"}
                            onRegenerate={() => generate(item, true)}
                          />
                        )}
                      </div>

                      <div>
                        <SectionLabel>Estrutura base da narrativa</SectionLabel>
                        <ol className="space-y-2 mt-1.5">
                          {item.detail.script.map((s, i) => (
                            <li key={s.step} className="flex gap-2.5 text-xs">
                              <span className="w-5 h-5 shrink-0 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] text-[10px] font-bold flex items-center justify-center">
                                {i + 1}
                              </span>
                              <span className="leading-relaxed text-[var(--mz-muted)]">
                                <strong className="text-[var(--mz-text)]">
                                  {s.step}
                                </strong>{" "}
                                — {s.goal}.<br />
                                {s.guide}
                              </span>
                            </li>
                          ))}
                        </ol>
                      </div>

                      <p className="text-[10px] text-[var(--mz-muted)]">
                        Fonte: {item.source.name}. {item.detail.caveat}
                      </p>

                      <div className="flex items-center justify-between gap-2 pt-1">
                        <Link
                          href={`/dashboard/conteudo?pauta=${encodeURIComponent(
                            item.title
                          )}&gancho=${encodeURIComponent(item.detail.hook)}`}
                          className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-text)] hover:text-[var(--mz-gold-text)]"
                        >
                          <PenTool className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          Moldar no Estúdio
                          <ArrowUpRight className="w-3.5 h-3.5 opacity-60" />
                        </Link>
                        <div className="flex items-center gap-2">
                          {onSave && (
                            <button
                              type="button"
                              disabled={saved[item.id]}
                              onClick={() => {
                                setSaved((p) => ({ ...p, [item.id]: true }));
                                onSave(item);
                              }}
                              className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-[11px] font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] cursor-pointer"
                            >
                              {saved[item.id] ? (
                                <>
                                  <Check className="w-3 h-3" /> Salvo
                                </>
                              ) : (
                                <>
                                  <Bookmark className="w-3 h-3" /> Salvar
                                </>
                              )}
                            </button>
                          )}
                          {item.source.url && (
                            <a
                              href={item.source.url}
                              target="_blank"
                              rel="noreferrer"
                              title="Abrir fonte original"
                              className="p-1 text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                            >
                              <ExternalLink className="w-3.5 h-3.5" />
                            </a>
                          )}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </article>
          );
        })}
      </div>

      {offline && offline.length > 0 && (
        <p className="mt-4 text-[10px] text-[var(--mz-muted)] leading-relaxed">
          Fontes indisponíveis agora:{" "}
          {offline
            .map((s) =>
              s.status === "not_connected" ? `${s.name} (não conectado)` : s.name
            )
            .join(" · ")}
          .
        </p>
      )}
    </div>
  );
}

interface AiScript {
  tese: string;
  inimigo_comum?: string;
  formato_recomendado: string;
  por_que_este_formato?: string;
  gancho: string;
  ganchos_alternativos?: string[];
  roteiro: { etapa: string; texto: string; direcao_visual?: string }[];
  legenda: string;
  chamada_para_acao: string;
  referencias_do_swipe?: { titulo: string; como_foi_usada: string }[];
  lacunas_de_dados?: string[];
  modelo?: string;
  insumos?: { campos_do_cliente: string[]; referencias_do_swipe: string[] };
}

function AiScriptView({
  s,
  busy,
  onRegenerate,
}: {
  s: AiScript;
  busy: boolean;
  onRegenerate: () => void;
}) {
  const [copied, setCopied] = useState(false);
  const copyAll = () => {
    const txt = [
      `TESE: ${s.tese}`,
      s.inimigo_comum ? `INIMIGO COMUM: ${s.inimigo_comum}` : "",
      `FORMATO: ${s.formato_recomendado}`,
      `GANCHO: ${s.gancho}`,
      "",
      "ROTEIRO:",
      ...s.roteiro.map((r, i) => `${i + 1}. [${r.etapa}] ${r.texto}`),
      "",
      `LEGENDA:\n${s.legenda}`,
      `CTA: ${s.chamada_para_acao}`,
    ]
      .filter(Boolean)
      .join("\n");
    navigator.clipboard.writeText(txt);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="rounded-2xl border border-[var(--mz-gold-rule)] bg-[var(--mz-gold-soft)] p-3.5 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
          Roteiro personalizado pelo Gemini
        </span>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={copyAll}
            className="px-2.5 py-1 rounded-full bg-[var(--mz-surface)] text-[10px] font-semibold text-[var(--mz-text)] border border-[var(--mz-rule)] hover:bg-[var(--mz-subtle)] cursor-pointer"
          >
            {copied ? "Copiado!" : "Copiar tudo"}
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={onRegenerate}
            title="Gerar outra variação com IA"
            className="p-1 rounded-full text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
          >
            <RefreshCw className={`w-3 h-3 ${busy ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      <div className="text-xs space-y-2 text-[var(--mz-text)]">
        <div>
          <span className="text-[9px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Tese da peça
          </span>
          <p className="font-semibold">{s.tese}</p>
        </div>

        <div>
          <span className="text-[9px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Gancho aplicado
          </span>
          <p className="italic">“{s.gancho}”</p>
        </div>

        <div>
          <span className="text-[9px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block mb-1">
            Roteiro passo a passo
          </span>
          <ol className="space-y-1.5 pl-0">
            {s.roteiro.map((r, i) => (
              <li
                key={i}
                className="text-[11px] leading-relaxed p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule-subtle)]"
              >
                <strong className="text-[var(--mz-gold-text)]">
                  [{r.etapa}]
                </strong>{" "}
                {r.texto}
                {r.direcao_visual && (
                  <span className="block mt-0.5 text-[10px] text-[var(--mz-muted)] italic">
                    Visual: {r.direcao_visual}
                  </span>
                )}
              </li>
            ))}
          </ol>
        </div>

        <div>
          <span className="text-[9px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Legenda pronta
          </span>
          <p className="text-[11px] whitespace-pre-wrap leading-relaxed p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule-subtle)] font-mono text-[10.5px]">
            {s.legenda}
          </p>
        </div>

        <div className="flex items-center justify-between text-[11px] pt-1">
          <span>
            <strong>CTA:</strong> {s.chamada_para_acao}
          </span>
        </div>

        {s.referencias_do_swipe && s.referencias_do_swipe.length > 0 && (
          <div className="pt-2 border-t border-[var(--mz-gold-rule)] text-[10px] text-[var(--mz-muted)]">
            <strong>Inspirado em cartas/swipes:</strong>{" "}
            {s.referencias_do_swipe.map((r) => r.titulo).join(", ")}.
          </div>
        )}
      </div>
    </div>
  );
}

function Block({
  label,
  children,
}: {
  label: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <SectionLabel>{label}</SectionLabel>
      <div className="text-xs leading-relaxed text-[var(--mz-text)] mt-1">
        {children}
      </div>
    </div>
  );
}

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <h4 className="text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
      {children}
    </h4>
  );
}
