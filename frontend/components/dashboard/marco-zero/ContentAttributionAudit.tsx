"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  RotateCw,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  ShieldCheck,
  TrendingUp,
  BarChart2,
  Layers,
  Heart,
  MessageCircle,
  Radar,
  Copy,
  Check,
  Link2,
} from "lucide-react";

interface WatchingPieceItem {
  id: number;
  tracking_code: string;
  title: string;
  format: string;
  watched_hook: string;
  content_template: string;
  caption_template: string;
  editorial_slot_id?: string | null;
  marked_ready_at?: string | null;
  surveillance_status: string;
}

interface AuditItem {
  shortcode: string;
  url: string;
  first_line_hook: string;
  likes: number;
  comments: number;
  media_type: string;
  published_at: string;
  is_attributed: boolean;
  status_label: string;
  matched_piece_id: number | null;
  matched_piece_title: string | null;
  matched_hook: string | null;
  match_method: string | null;
  confidence_score: number;
}

interface AttributionResponse {
  summary: {
    total_studio_pieces: number;
    watching_count?: number;
    audited_posts_total: number;
    attributed_posts_count: number;
    unattributed_posts_count: number;
    attribution_rate_percent: number;
  };
  watching_pieces?: WatchingPieceItem[];
  performance: {
    attributed_likes: number;
    attributed_comments: number;
    total_interactions: number;
    template_breakdown: {
      template: string;
      posts_count: number;
      total_likes: number;
      total_comments: number;
      avg_likes: number;
      avg_comments: number;
    }[];
  };
  audit_items: AuditItem[];
  policy: string;
  verified_at: string;
}

export function ContentAttributionAudit() {
  const [data, setData] = useState<AttributionResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState<string | null>(null);
  const [copiedWatchId, setCopiedWatchId] = useState<number | null>(null);
  const [urlInputByPiece, setUrlInputByPiece] = useState<Record<number, string>>({});
  const [publishingPieceId, setPublishingPieceId] = useState<number | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getHeaders = (): Record<string, string> => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    return {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };
  };

  const fetchAttribution = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/content/attribution`, {
        headers: getHeaders(),
      });
      if (res.ok) {
        const json = await res.json();
        setData(json);
      }
    } catch {
      // falha silenciosa
    } finally {
      setLoading(false);
    }
  }, [API_URL]);

  useEffect(() => {
    fetchAttribution();
  }, [fetchAttribution]);

  const handleSyncApify = async () => {
    setSyncing(true);
    setFeedbackMsg(null);
    try {
      const res = await fetch(`${API_URL}/api/content/attribution/reconcile?run_apify_live=true`, {
        method: "POST",
        headers: getHeaders(),
      });
      if (res.ok) {
        const json = await res.json();
        setData(json);
        setFeedbackMsg("Conferência atualizada com sucesso com os dados do Apify!");
      }
    } catch {
      setFeedbackMsg("Erro ao sincronizar. Verifique a chave do Apify.");
    } finally {
      setSyncing(false);
      setTimeout(() => setFeedbackMsg(null), 4000);
    }
  };

  const handleManualPublishLink = async (pieceId: number) => {
    const url = (urlInputByPiece[pieceId] || "").trim();
    if (!url) return;
    setPublishingPieceId(pieceId);
    try {
      const res = await fetch(`${API_URL}/api/content/pieces/${pieceId}/publish-record`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify({ published_url: url }),
      });
      if (res.ok) {
        setFeedbackMsg("Link da publicação vinculado! O radar passará a acompanhar as métricas deste post.");
        await fetchAttribution();
      }
    } catch {
      // ignore
    } finally {
      setPublishingPieceId(null);
      setTimeout(() => setFeedbackMsg(null), 4000);
    }
  };

  if (loading && !data) {
    return (
      <div className="py-20 text-center space-y-3">
        <RotateCw className="w-6 h-6 text-[var(--mz-gold)] animate-spin mx-auto" />
        <p className="text-xs text-[var(--mz-muted)]">Auditando correspondência de ganchos no Instagram...</p>
      </div>
    );
  }

  const summary = data?.summary || {
    total_studio_pieces: 0,
    audited_posts_total: 0,
    attributed_posts_count: 0,
    unattributed_posts_count: 0,
    attribution_rate_percent: 0,
  };

  const perf = data?.performance || {
    attributed_likes: 0,
    attributed_comments: 0,
    total_interactions: 0,
    template_breakdown: [],
  };

  return (
    <div className="space-y-6">
      {/* HEADER DE ACOMPANHAMENTO DE PUBLICAÇÕES */}
      <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-[var(--mz-gold-text)]" />
              <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                Monitoramento de Publicações e Desempenho
              </h2>
            </div>
            <p className="text-xs text-[var(--mz-muted)] max-w-2xl leading-relaxed">
              Comparação entre os roteiros criados no Estúdio e as publicações do seu perfil no Instagram.
              Publicações com a <strong className="text-[var(--mz-text)]">1ª linha da legenda</strong> ou estrutura reconhecida entram automaticamente no seu histórico de resultados.
            </p>
          </div>

          <button
            type="button"
            onClick={handleSyncApify}
            disabled={syncing}
            className="mz-btn-primary inline-flex items-center gap-2 px-4 py-2.5 text-xs font-bold cursor-pointer disabled:opacity-50 shrink-0 self-start sm:self-auto"
          >
            <RotateCw className={`w-3.5 h-3.5 text-[var(--mz-action-accent)] ${syncing ? "animate-spin" : ""}`} />
            {syncing ? "Atualizando dados..." : "Atualizar Publicações do Instagram"}
          </button>
        </div>

        {feedbackMsg && (
          <div className="p-3 rounded-xl bg-[var(--mz-gold)]/10 border border-[var(--mz-gold)] text-xs text-[var(--mz-text)] font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
            <span>{feedbackMsg}</span>
          </div>
        )}

        {/* METRICS GRID */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-2">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
              Roteiros no Estúdio
            </span>
            <strong className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-1 block">
              {summary.total_studio_pieces}
            </strong>
            <span className="text-[11px] text-[var(--mz-muted)]">Conteúdos criados</span>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
              Publicações do Estúdio
            </span>
            <strong className="font-abhaya text-2xl font-bold text-[var(--mz-gold-text)] mt-1 block">
              {summary.attributed_posts_count}
            </strong>
            <span className="text-[11px] text-[var(--mz-muted)]">
              {summary.attribution_rate_percent}% dos posts avaliados
            </span>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            <span className="text-[10px] font-bold uppercase tracking-wider text-[#B83B32] block">
              Publicações Avulsas
            </span>
            <strong className="font-abhaya text-2xl font-bold text-[#B83B32] mt-1 block">
              {summary.unattributed_posts_count}
            </strong>
            <span className="text-[11px] text-[var(--mz-muted)]">Criadas fora do Estúdio</span>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
              Interações nos Posts do Estúdio
            </span>
            <strong className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-1 flex items-center gap-2">
              <span>{perf.total_interactions}</span>
              <span className="text-xs text-[var(--mz-muted)] font-normal">interações</span>
            </strong>
            <div className="flex items-center gap-3 text-[11px] text-[var(--mz-muted)] mt-1">
              <span className="flex items-center gap-1">
                <Heart className="w-3 h-3 text-[var(--mz-gold-text)]" /> {perf.attributed_likes}
              </span>
              <span className="flex items-center gap-1">
                <MessageCircle className="w-3 h-3 text-[var(--mz-gold-text)]" /> {perf.attributed_comments}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* MONITORAMENTO DE CONTEÚDOS PRONTOS AGUARDANDO PUBLICAÇÃO */}
      <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[var(--mz-gold)] opacity-75" />
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-[var(--mz-gold)]" />
              </span>
              <Radar className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)]">
                Conteúdos Prontos em Monitoramento ({data?.watching_pieces?.length || 0})
              </h3>
            </div>
            <p className="text-xs text-[var(--mz-muted)] max-w-2xl leading-relaxed">
              Roteiros finalizados no Estúdio que o sistema está acompanhando. Assim que você publicar mantendo a{" "}
              <strong className="text-[var(--mz-text)]">1ª linha da legenda</strong>, o Marco Zero
              identifica o post automaticamente e passa a registrar curtidas e comentários.
            </p>
          </div>
          <span className="px-3 py-1 rounded-full bg-[var(--mz-gold)]/15 border border-[var(--mz-gold)]/40 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] self-start sm:self-auto">
            Monitoramento Ativo
          </span>
        </div>

        {!data?.watching_pieces || data.watching_pieces.length === 0 ? (
          <div className="p-5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)] text-center">
            Nenhum conteúdo aguardando publicação no momento. Finalize um roteiro na Linha Editorial e clique em{" "}
            <strong className="text-[var(--mz-text)]">&ldquo;Conteúdo Pronto · Monitorar Publicação&rdquo;</strong> para iniciar o acompanhamento.
          </div>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-2 2xl:grid-cols-3 gap-3.5">
            {data.watching_pieces.map((wp) => (
              <div
                key={wp.id}
                className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/35 flex flex-col justify-between gap-4"
              >
                <div className="space-y-1.5 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[10px] font-bold uppercase tracking-wider">
                      {wp.tracking_code}
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-gold)]/15 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/35 font-mono text-[10px] font-bold uppercase tracking-wider">
                      {wp.format}
                    </span>
                    <span className="text-[11px] text-[var(--mz-muted)] truncate">
                      {wp.content_template}
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-[var(--mz-text)]">{wp.title}</h4>
                  <div className="p-2.5 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex items-center justify-between gap-3">
                    <div className="min-w-0">
                      <span className="block font-mono text-[9px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                        1ª Linha Monitorada:
                      </span>
                      <p className="text-xs font-medium text-[var(--mz-text)] truncate">
                        &ldquo;{wp.watched_hook}&rdquo;
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        navigator.clipboard.writeText(wp.watched_hook);
                        setCopiedWatchId(wp.id);
                        setTimeout(() => setCopiedWatchId(null), 1800);
                      }}
                      className="shrink-0 inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-[var(--mz-subtle)] hover:bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-[11px] font-semibold text-[var(--mz-text)] cursor-pointer"
                    >
                      {copiedWatchId === wp.id ? (
                        <>
                          <Check className="w-3 h-3 text-emerald-600" /> Copiado
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" /> Copiar 1ª linha
                        </>
                      )}
                    </button>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 shrink-0">
                  <div className="relative flex-1">
                    <Link2 className="w-3.5 h-3.5 text-[var(--mz-muted)] absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="url"
                      value={urlInputByPiece[wp.id] || ""}
                      onChange={(e) =>
                        setUrlInputByPiece((prev) => ({ ...prev, [wp.id]: e.target.value }))
                      }
                      placeholder="Já publicou? Cole o link aqui (opcional)"
                      className="pl-8 pr-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] w-full"
                    />
                  </div>
                  <button
                    type="button"
                    disabled={!urlInputByPiece[wp.id]?.trim() || publishingPieceId === wp.id}
                    onClick={() => handleManualPublishLink(wp.id)}
                    className="mz-btn-secondary px-3 py-2 text-xs font-semibold cursor-pointer disabled:opacity-40 whitespace-nowrap"
                  >
                    {publishingPieceId === wp.id ? "Vinculando..." : "Confirmar Post"}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* PERFORMANCE POR TEMPLATE */}
      {perf.template_breakdown && perf.template_breakdown.length > 0 && (
        <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)] flex items-center gap-2">
            <BarChart2 className="w-4 h-4 text-[var(--mz-gold-text)]" />
            Desempenho por Formato e Modelo Utilizado
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 xl:grid-cols-4 gap-3">
            {perf.template_breakdown.map((t) => (
              <div key={t.template} className="p-3.5 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)]">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                  {t.template}
                </span>
                <p className="text-sm font-bold text-[var(--mz-text)] mt-1">
                  {t.posts_count} {t.posts_count === 1 ? "conteúdo publicado" : "conteúdos publicados"}
                </p>
                <p className="text-xs text-[var(--mz-muted)] mt-0.5">
                  Média: {t.avg_likes} curtidas · {t.avg_comments} comentários
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* AUDITORIA POST A POST */}
      <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
        <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)] flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-[var(--mz-gold-text)]" />
          Histórico de Publicações do Instagram
        </h3>

        {(!data?.audit_items || data.audit_items.length === 0) ? (
          <div className="py-12 text-center text-xs text-[var(--mz-muted)]">
            Nenhuma publicação encontrada recentemente. Conecte seu perfil do Instagram em Configurações para iniciar.
          </div>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-2 2xl:grid-cols-3 gap-3.5">
            {data.audit_items.map((item, idx) => (
              <div
                key={item.shortcode || idx}
                className={`p-4 rounded-xl border transition-all flex flex-col justify-between gap-4 ${
                  item.is_attributed
                    ? "border-[var(--mz-gold)]/40 bg-[var(--mz-subtle)]"
                    : "border-[var(--mz-rule)] bg-[var(--mz-surface)] opacity-85"
                }`}
              >
                <div className="space-y-1.5 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span
                      className={`text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full ${
                        item.is_attributed
                          ? "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/40"
                          : "bg-neutral-800 text-neutral-400 border border-neutral-700"
                      }`}
                    >
                      {item.status_label}
                    </span>

                    <span className="text-[11px] text-[var(--mz-muted)]">
                      {item.media_type} · {item.published_at ? new Date(item.published_at).toLocaleDateString("pt-BR") : "Recente"}
                    </span>
                  </div>

                  {/* GANCHO DETECTADO (PRIMEIRA LINHA) */}
                  <p className="text-xs sm:text-sm font-semibold text-[var(--mz-text)] line-clamp-2">
                    &ldquo;{item.first_line_hook || "Sem legenda"}&rdquo;
                  </p>

                  {item.is_attributed && item.matched_piece_title && (
                    <p className="text-[11px] text-[var(--mz-gold-text)]">
                      ✓ Vinculado ao roteiro: <strong>{item.matched_piece_title}</strong> ({Math.round(item.confidence_score * 100)}%)
                    </p>
                  )}

                  {!item.is_attributed && (
                    <p className="text-[11px] text-[#B83B32]">
                      Publicação criada fora do Estúdio.
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-4 shrink-0 justify-between pt-2 border-t border-[var(--mz-rule-subtle)]">
                  <div className="flex items-center gap-3 text-xs text-[var(--mz-muted)]">
                    <span className="flex items-center gap-1 font-semibold text-[var(--mz-text)]">
                      <Heart className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> {item.likes}
                    </span>
                    <span className="flex items-center gap-1 font-semibold text-[var(--mz-text)]">
                      <MessageCircle className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> {item.comments}
                    </span>
                  </div>

                  {item.url && (
                    <a
                      href={item.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="p-2 rounded-lg border border-[var(--mz-rule)] hover:border-[var(--mz-gold)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors"
                      title="Abrir post no Instagram"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default ContentAttributionAudit;
