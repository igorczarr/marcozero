"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  Building2,
  Users,
  CheckCircle2,
  AlertTriangle,
  Plus,
  RotateCw,
  ArrowRight,
  Copy,
  Trash2,
  Check,
  MessageSquare,
  FileText,
  Layers,
  ShieldCheck,
  Instagram,
} from "lucide-react";
import { getSafeAvatarUrl } from "@/lib/avatar";
import {
  AccessibleWorkspacesSummary,
  AgencyApprovalQueueItem,
  AgencyClientPortfolioCard,
  AgencyPlanTemplate,
  AgencyPortfolioResponse,
  AgencyTeamMember,
} from "./types";
import { exportHtmlDocumentToPdf } from "@/lib/exportContentPdf";

interface AgencyPortfolioViewProps {
  apiUrl: string;
  getAuthHeaders: () => Record<string, string>;
  activeTenantId: number | null;
  activeRootPlanId: number | null;
  workspacesSummary: AccessibleWorkspacesSummary | null;
  onSelectClientWorkspace: (tenantId: number, targetTab?: "plan" | "production" | "metrics") => void;
  onWorkspacesChanged: () => Promise<void>;
}

const PACE_PILL: Record<string, { label: string; cls: string }> = {
  ahead: { label: "Adiantado", cls: "bg-emerald-600/15 text-emerald-800 border-emerald-600/35" },
  on_track: { label: "No Prazo", cls: "bg-[#EFE9DC] text-[#8A6832] border-[#C7A96F]" },
  at_risk: { label: "Em Atenção", cls: "bg-amber-500/15 text-amber-800 border-amber-500/35" },
  behind: { label: "Atrasado", cls: "bg-rose-500/15 text-rose-800 border-rose-500/35" },
};

const AGENCY_ROLE_OPTIONS = [
  {
    value: "strategist",
    label: "Estrategista",
    desc: "Cria e recalibra planos, produz pautas, aprova internamente e exporta PDFs.",
  },
  {
    value: "copywriter",
    label: "Redator (Copywriter)",
    desc: "Produz e edita roteiros e legendas na fila semanal (sem alterar plano nem aprovar).",
  },
  {
    value: "designer",
    label: "Diretor de Arte / Designer",
    desc: "Consulta roteiros e ajusta a direção visual e ativos distintivos das peças.",
  },
  {
    value: "client_approver",
    label: "Aprovador do Cliente",
    desc: "Visualiza o plano e aprova ou solicita ajustes nas peças em revisão.",
  },
];

export default function AgencyPortfolioView({
  apiUrl,
  getAuthHeaders,
  activeTenantId,
  activeRootPlanId,
  workspacesSummary,
  onSelectClientWorkspace,
  onWorkspacesChanged,
}: AgencyPortfolioViewProps) {
  const [portfolio, setPortfolio] = useState<AgencyPortfolioResponse | null>(null);
  const [approvalQueue, setApprovalQueue] = useState<AgencyApprovalQueueItem[]>([]);
  const [templates, setTemplates] = useState<AgencyPlanTemplate[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [feedback, setFeedback] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  // Criação de novo cliente na carteira
  const [newClientOpen, setNewClientOpen] = useState<boolean>(false);
  const [newClientName, setNewClientName] = useState<string>("");
  const [newClientNiche, setNewClientNiche] = useState<string>("Consultoria & Serviços");
  const [newClientHandle, setNewClientHandle] = useState<string>("");
  const [creatingClient, setCreatingClient] = useState<boolean>(false);

  // Gestão de equipe por cliente
  const [teamClientId, setTeamClientId] = useState<number | null>(null);
  const [teamMembers, setTeamMembers] = useState<AgencyTeamMember[]>([]);
  const [teamMyRole, setTeamMyRole] = useState<string>("owner");
  const [inviteEmail, setInviteEmail] = useState<string>("");
  const [inviteRole, setInviteRole] = useState<string>("copywriter");
  const [inviting, setInviting] = useState<boolean>(false);

  // Fila de aprovação interna
  const [queueNotesByItem, setQueueNotesByItem] = useState<Record<number, string>>({});
  const [decidingItemId, setDecidingItemId] = useState<number | null>(null);

  // Modelos de plano reutilizáveis
  const [templateName, setTemplateName] = useState<string>("");
  const [targetApplyTenantId, setTargetApplyTenantId] = useState<number | "">("");
  const [savingTemplate, setSavingTemplate] = useState<boolean>(false);
  const [applyingTemplateId, setApplyingTemplateId] = useState<number | null>(null);

  const loadAgencyHub = useCallback(async () => {
    setLoading(true);
    try {
      const [pRes, qRes, tRes] = await Promise.all([
        fetch(`${apiUrl}/api/studio/agency/portfolio`, { headers: getAuthHeaders() }),
        fetch(`${apiUrl}/api/studio/agency/approval-queue`, { headers: getAuthHeaders() }),
        fetch(`${apiUrl}/api/studio/agency/templates`, { headers: getAuthHeaders() }),
      ]);
      if (pRes.ok) {
        const pData: AgencyPortfolioResponse = await pRes.json();
        setPortfolio(pData);
        if (!teamClientId && pData.clients.length > 0) {
          setTeamClientId(activeTenantId || pData.clients[0].tenant_id);
        }
        if (targetApplyTenantId === "" && pData.clients.length > 0) {
          setTargetApplyTenantId(pData.clients[0].tenant_id);
        }
      }
      if (qRes.ok) {
        const qData = await qRes.json();
        setApprovalQueue(qData.queue || []);
      }
      if (tRes.ok) {
        const tData = await tRes.json();
        setTemplates(tData.templates || []);
      }
    } finally {
      setLoading(false);
    }
  }, [activeTenantId, apiUrl, getAuthHeaders, targetApplyTenantId, teamClientId]);

  const loadClientTeam = useCallback(
    async (tenantId: number) => {
      const res = await fetch(`${apiUrl}/api/studio/agency/clients/${tenantId}/team`, {
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setTeamMembers(data.team || []);
        setTeamMyRole(data.my_role || "strategist");
      }
    },
    [apiUrl, getAuthHeaders]
  );

  useEffect(() => {
    loadAgencyHub();
  }, [loadAgencyHub]);

  useEffect(() => {
    if (teamClientId) {
      loadClientTeam(teamClientId);
    }
  }, [teamClientId, loadClientTeam]);

  const handleCreateClient = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanHandle = newClientHandle.trim().replace(/^@+/, "");
    if (!newClientName.trim()) return;
    if (!cleanHandle || !/^[a-zA-Z0-9._]{1,30}$/.test(cleanHandle)) {
      setFeedback({
        type: "err",
        text: "Informe um @ do Instagram válido (ex.: @suamarca) para vincular o cliente ao estúdio.",
      });
      return;
    }
    setCreatingClient(true);
    setFeedback(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/agency/workspaces`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          name: newClientName.trim(),
          niche: newClientNiche.trim() || "Consultoria & Serviços",
          social_handle: `@${cleanHandle}`,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setFeedback({ type: "err", text: data.detail || "Não foi possível criar o cliente." });
        return;
      }
      setNewClientName("");
      setNewClientHandle("");
      setNewClientOpen(false);
      setFeedback({ type: "ok", text: `Cliente '${data.name}' adicionado à carteira.` });
      await onWorkspacesChanged();
      await loadAgencyHub();
    } finally {
      setCreatingClient(false);
    }
  };

  const handleInviteMember = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!teamClientId || !inviteEmail.trim()) return;
    setInviting(true);
    setFeedback(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/agency/clients/${teamClientId}/team`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          email: inviteEmail.trim(),
          role: inviteRole,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setFeedback({ type: "err", text: data.detail || "Falha ao adicionar membro na equipe." });
        return;
      }
      setInviteEmail("");
      setFeedback({
        type: "ok",
        text: `${data.email} alocado como ${data.role_label} neste cliente.`,
      });
      await loadClientTeam(teamClientId);
    } finally {
      setInviting(false);
    }
  };

  const handleRemoveMember = async (memberUserId: number) => {
    if (!teamClientId) return;
    const res = await fetch(
      `${apiUrl}/api/studio/agency/clients/${teamClientId}/team/${memberUserId}`,
      {
        method: "DELETE",
        headers: getAuthHeaders(),
      }
    );
    if (res.ok) {
      await loadClientTeam(teamClientId);
      setFeedback({ type: "ok", text: "Acesso do membro removido deste cliente." });
    }
  };

  const handleQueueDecision = async (
    item: AgencyApprovalQueueItem,
    decision: "approved" | "changes_requested"
  ) => {
    const notes = (queueNotesByItem[item.item_id] || "").trim();
    if (decision === "changes_requested" && !notes) {
      setFeedback({
        type: "err",
        text: "Informe a orientação de ajuste antes de devolver a peça para a redação.",
      });
      return;
    }
    setDecidingItemId(item.item_id);
    setFeedback(null);
    try {
      const res = await fetch(
        `${apiUrl}/api/studio/agency/approval-queue/${item.item_id}/decide`,
        {
          method: "POST",
          headers: getAuthHeaders(),
          body: JSON.stringify({ decision, notes: notes || undefined }),
        }
      );
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setFeedback({ type: "err", text: data.detail || "Não foi possível registrar decisão." });
        return;
      }
      setFeedback({
        type: "ok",
        text:
          decision === "approved"
            ? `Peça '${item.title}' aprovada na fila consolidada.`
            : `Ajuste solicitado para '${item.title}'.`,
      });
      await loadAgencyHub();
    } finally {
      setDecidingItemId(null);
    }
  };

  const handleExportClientMonthlyPdf = async (card: AgencyClientPortfolioCard) => {
    const pid = card.root_plan_id || card.plan_1m_id;
    if (!pid) return;
    const res = await fetch(`${apiUrl}/api/studio/exports/plans/${pid}/monthly-report.html`, {
      headers: getAuthHeaders(),
    });
    if (res.ok) {
      const html = await res.text();
      await exportHtmlDocumentToPdf(html, `relatorio-${card.name.toLowerCase().replace(/\s+/g, "-")}.pdf`, "pdf");
    }
  };

  const handleSaveCurrentPlanAsTemplate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeRootPlanId || !templateName.trim()) return;
    setSavingTemplate(true);
    setFeedback(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/agency/templates`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          plan_id: activeRootPlanId,
          name: templateName.trim(),
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setFeedback({ type: "err", text: data.detail || "Falha ao salvar modelo de plano." });
        return;
      }
      setTemplateName("");
      setFeedback({ type: "ok", text: `Modelo '${data.name}' salvo na biblioteca da agência.` });
      await loadAgencyHub();
    } finally {
      setSavingTemplate(false);
    }
  };

  const handleApplyTemplate = async (tplId: number) => {
    if (!targetApplyTenantId) return;
    setApplyingTemplateId(tplId);
    setFeedback(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/agency/templates/${tplId}/apply`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ tenant_id: Number(targetApplyTenantId) }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setFeedback({
          type: "err",
          text: data.detail || "Não foi possível aplicar o modelo (verifique se o cliente já preencheu os Dados do Negócio).",
        });
        return;
      }
      setFeedback({
        type: "ok",
        text: "Plano de 4 horizontes gerado com sucesso a partir do modelo da agência.",
      });
      await loadAgencyHub();
      onSelectClientWorkspace(Number(targetApplyTenantId), "plan");
    } finally {
      setApplyingTemplateId(null);
    }
  };

  const handleDeleteTemplate = async (tplId: number) => {
    const res = await fetch(`${apiUrl}/api/studio/agency/templates/${tplId}`, {
      method: "DELETE",
      headers: getAuthHeaders(),
    });
    if (res.ok) {
      await loadAgencyHub();
    }
  };

  return (
    <section aria-label="Central Operacional Modo Agência" className="space-y-8">
      {/* CABEÇALHO DO PORTFÓLIO */}
      <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2 font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
            <Building2 className="w-4 h-4" />
            <span>MODO AGÊNCIA · GESTÃO DE CARTEIRA, EQUIPES E FILA DE APROVAÇÃO</span>
          </div>
          <h2 className="font-abhaya text-2xl sm:text-4xl font-bold text-[var(--mz-text)]">
            Visão Consolidada do Portfólio
          </h2>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-2xl">
            Acompanhe a saúde estratégica de todos os clientes em uma única tela, delegue por papel (Estrategista, Redator, Designer, Aprovador) e reaproveite estruturas vencedoras de plano.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {workspacesSummary?.can_create_workspace && (
            <button
              type="button"
              onClick={() => setNewClientOpen((v) => !v)}
              aria-label="Adicionar novo cliente na carteira"
              className="mz-btn-primary py-2.5 px-4 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <Plus className="w-4 h-4" />
              <span>Novo Cliente ({workspacesSummary.owned_workspaces_count}/{workspacesSummary.max_workspaces})</span>
            </button>
          )}
          <button
            type="button"
            onClick={loadAgencyHub}
            aria-label="Atualizar dados do portfólio da agência"
            className="mz-btn-secondary py-2.5 px-3.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <RotateCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            <span>Atualizar Carteira</span>
          </button>
        </div>
      </div>

      {feedback && (
        <div
          role="status"
          className={`p-4 rounded-2xl text-xs font-medium flex items-center gap-2.5 ${
            feedback.type === "ok"
              ? "bg-emerald-600/10 border border-emerald-600/30 text-emerald-900"
              : "bg-rose-500/10 border border-rose-500/30 text-rose-900"
          }`}
        >
          {feedback.type === "ok" ? (
            <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-700" />
          ) : (
            <AlertTriangle className="w-4 h-4 shrink-0 text-rose-700" />
          )}
          <span>{feedback.text}</span>
        </div>
      )}

      {/* FORMULÁRIO RÁPIDO: NOVO CLIENTE */}
      {newClientOpen && (
        <form
          onSubmit={handleCreateClient}
          className="p-5 sm:p-6 rounded-2xl bg-[var(--mz-surface)] border border-[#8A6832] grid grid-cols-1 md:grid-cols-12 gap-3 items-end"
        >
          <div className="md:col-span-4">
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Nome do Cliente / Marca
            </label>
            <input
              type="text"
              required
              value={newClientName}
              onChange={(e) => setNewClientName(e.target.value)}
              placeholder="Ex.: Instituto Vértice Saúde"
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>
          <div className="md:col-span-4">
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Nicho / Segmento
            </label>
            <input
              type="text"
              required
              value={newClientNiche}
              onChange={(e) => setNewClientNiche(e.target.value)}
              placeholder="Ex.: Medicina Integrativa"
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>
          <div className="md:col-span-2">
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              @ Instagram *
            </label>
            <input
              type="text"
              required
              value={newClientHandle}
              onChange={(e) => setNewClientHandle(e.target.value)}
              placeholder="@perfil_do_cliente"
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>
          <div className="md:col-span-2 flex gap-2">
            <button
              type="submit"
              disabled={creatingClient}
              className="w-full mz-btn-primary py-2.5 px-3 text-xs font-bold cursor-pointer disabled:opacity-45"
            >
              {creatingClient ? "Criando..." : "Criar Conta"}
            </button>
          </div>
        </form>
      )}

      {/* INDICADORES MACRO DO PORTFÓLIO */}
      {portfolio && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
          <div className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
              Clientes na Carteira
            </span>
            <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
              {portfolio.total_clients}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)]">Operação ativa no Estúdio</p>
          </div>
          <div className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
              Clientes em Atenção
            </span>
            <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
              {portfolio.clients_needing_attention}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)]">Com meta atrasada ou pauta vencida</p>
          </div>
          <div className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
              Pautas Atrasadas
            </span>
            <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
              {portfolio.total_overdue_items}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)]">Pendentes de produção/aprovação</p>
          </div>
          <div className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
              Aprovações do Cliente
            </span>
            <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
              {portfolio.total_pending_client_approvals}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)]">Aguardando retorno via link externo</p>
          </div>
        </div>
      )}

      {/* 1. CARTÕES DOS CLIENTES DO PORTFÓLIO */}
      <div className="space-y-3">
        <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
          1. CARTEIRA MULTI-CLIENTE · STATUS &amp; RELATÓRIOS POR CONTA
        </span>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {(portfolio?.clients || []).map((client) => {
            const isSelected = client.tenant_id === activeTenantId;
            const pace = client.worst_goal
              ? PACE_PILL[client.worst_goal.pace_status] || PACE_PILL.on_track
              : null;

            return (
              <div
                key={client.tenant_id}
                className={`p-5 rounded-2xl bg-[var(--mz-surface)] border flex flex-col justify-between gap-4 transition ${
                  isSelected ? "border-[#261810] ring-1 ring-[#261810]" : "border-[var(--mz-rule)]"
                }`}
              >
                <div className="space-y-2.5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-3 min-w-0">
                      {client.avatar_url && getSafeAvatarUrl(client.avatar_url) ? (
                        <img
                          src={getSafeAvatarUrl(client.avatar_url) || ""}
                          alt={client.name}
                          className="w-10 h-10 rounded-full object-cover border border-[#C7A86F]/50 shrink-0"
                        />
                      ) : (
                        <div className="w-10 h-10 rounded-full bg-[#131E34] text-[#EFEBE0] flex items-center justify-center font-abhaya text-lg font-bold shrink-0">
                          {(client.name || "C").charAt(0).toUpperCase()}
                        </div>
                      )}
                      <div className="min-w-0">
                        <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] block truncate">
                          {client.niche}
                        </span>
                        <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-tight truncate">
                          {client.name}
                        </h3>
                        <div className="flex items-center gap-1.5 text-[11px] font-semibold text-[var(--mz-muted)] mt-0.5">
                          <Instagram className="w-3 h-3 text-[#C7A86F]" />
                          <span>{client.instagram_handle || client.social_handle || "Sem @ vinculado"}</span>
                          {client.instagram_synced && typeof client.followers === "number" ? (
                            <span className="text-[10px] font-bold text-emerald-700">
                              · {client.followers.toLocaleString("pt-BR")} seg.
                            </span>
                          ) : (
                            <span className="text-[10px] text-amber-700">· Aguardando sync</span>
                          )}
                        </div>
                      </div>
                    </div>
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9.5px] font-bold text-[var(--mz-text)] shrink-0">
                      {client.my_role_label}
                    </span>
                  </div>

                  {client.has_plan ? (
                    <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1.5 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="text-[var(--mz-muted)]">Pautas Mês 1:</span>
                        <strong className="text-[var(--mz-text)]">
                          {client.approved_items_1m}/{client.total_items_1m} aprovadas · {client.published_items_1m} publicadas
                        </strong>
                      </div>
                      {client.worst_goal && pace && (
                        <div className="flex items-center justify-between gap-2 pt-1 border-t border-[var(--mz-rule-subtle)]">
                          <span className="text-[11px] text-[var(--mz-muted)] truncate">
                            Meta crítica: {client.worst_goal.label}
                          </span>
                          <span
                            className={`px-2 py-0.5 rounded-full border font-mono text-[9px] font-bold uppercase shrink-0 ${pace.cls}`}
                          >
                            {pace.label} ({client.worst_goal.achievement_pct}%)
                          </span>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-dashed border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
                      Plano de 4 horizontes ainda não gerado para este cliente.
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--mz-rule)]">
                  <button
                    type="button"
                    onClick={() => onSelectClientWorkspace(client.tenant_id, "plan")}
                    className="mz-btn-primary py-2 px-3 text-[11px] font-bold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <span>Abrir Estúdio</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                  <button
                    type="button"
                    onClick={() => setTeamClientId(client.tenant_id)}
                    className="mz-btn-secondary py-2 px-3 text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer"
                  >
                    <Users className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                    <span>Equipe</span>
                  </button>
                  {client.has_plan && (
                    <button
                      type="button"
                      onClick={() => handleExportClientMonthlyPdf(client)}
                      title="Exportar Relatório Mensal deste cliente"
                      className="py-2 px-2.5 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] text-[11px] font-bold text-[var(--mz-text)] inline-flex items-center gap-1 cursor-pointer"
                    >
                      <FileText className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                      <span>PDF</span>
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 2. FILA CONSOLIDADA DE APROVAÇÃO INTERNA + 3. EQUIPE E PAPÉIS */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* FILA MULTI-CLIENTE */}
        <div className="lg:col-span-7 p-6 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.15em] text-[var(--mz-gold-text)] block">
                2. FILA UNIFICADA DE REVISÃO INTERNA
              </span>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                Peças Aguardando Aprovação ({approvalQueue.length})
              </h3>
            </div>
          </div>

          {approvalQueue.length === 0 ? (
            <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
              Nenhuma peça pendente de revisão interna no portfólio. Quando redatores enviarem roteiros para revisão, eles aparecerão consolidados aqui.
            </div>
          ) : (
            <div className="space-y-3 max-h-96 overflow-y-auto pr-1">
              {approvalQueue.map((qItem) => (
                <div
                  key={qItem.item_id}
                  className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-[#261810] text-[#C7A96F] font-mono text-[9.5px] font-bold uppercase">
                        {qItem.client}
                      </span>
                      <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                        {qItem.format} · {qItem.scheduled_date}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={() => onSelectClientWorkspace(qItem.tenant_id, "production")}
                      className="text-[11px] font-bold text-[var(--mz-text)] underline cursor-pointer"
                    >
                      Abrir na Produção
                    </button>
                  </div>

                  <p className="text-xs sm:text-sm font-bold text-[var(--mz-text)]">{qItem.title}</p>

                  <div className="flex flex-col sm:flex-row gap-2">
                    <input
                      type="text"
                      value={queueNotesByItem[qItem.item_id] || ""}
                      onChange={(e) =>
                        setQueueNotesByItem((prev) => ({
                          ...prev,
                          [qItem.item_id]: e.target.value,
                        }))
                      }
                      placeholder="Observação para a redação (obrigatória ao pedir ajuste)"
                      aria-label={`Observação de revisão para ${qItem.title}`}
                      className="flex-1 px-3 py-1.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                    />
                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        type="button"
                        disabled={decidingItemId === qItem.item_id}
                        onClick={() => handleQueueDecision(qItem, "approved")}
                        className="px-3 py-1.5 rounded-xl bg-[#261810] text-[#FAF8F4] text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer"
                      >
                        <Check className="w-3.5 h-3.5 text-[#C7A96F]" />
                        <span>Aprovar</span>
                      </button>
                      <button
                        type="button"
                        disabled={decidingItemId === qItem.item_id}
                        onClick={() => handleQueueDecision(qItem, "changes_requested")}
                        className="px-3 py-1.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] font-bold text-[var(--mz-text)] inline-flex items-center gap-1 cursor-pointer"
                      >
                        <MessageSquare className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                        <span>Devolver</span>
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* EQUIPE E PAPÉIS POR CLIENTE */}
        <div className="lg:col-span-5 p-6 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.15em] text-[var(--mz-gold-text)] block">
              3. EQUIPES &amp; PERMISSÕES POR CLIENTE
            </span>
            <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
              Papéis no Workspace
            </h3>
          </div>

          <div>
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Cliente Selecionado
            </label>
            <select
              value={teamClientId || ""}
              onChange={(e) => setTeamClientId(Number(e.target.value))}
              aria-label="Selecionar cliente para gerenciar equipe"
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
            >
              {(portfolio?.clients || []).map((c) => (
                <option key={c.tenant_id} value={c.tenant_id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-2">
            {teamMembers.map((m) => (
              <div
                key={`${m.user_id}-${m.role}`}
                className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center justify-between gap-2"
              >
                <div className="min-w-0">
                  <p className="text-xs font-bold text-[var(--mz-text)] truncate">
                    {m.name || m.email || `Usuário #${m.user_id}`}
                  </p>
                  <p className="font-mono text-[10px] text-[var(--mz-gold-text)]">
                    {m.role_label} {m.email ? `· ${m.email}` : ""}
                  </p>
                </div>
                {teamMyRole === "owner" && m.role !== "owner" && (
                  <button
                    type="button"
                    onClick={() => handleRemoveMember(m.user_id)}
                    aria-label={`Remover ${m.email || m.name} deste cliente`}
                    className="p-1.5 rounded-lg text-[var(--mz-muted)] hover:text-rose-700 cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            ))}
          </div>

          {teamMyRole === "owner" && (
            <form onSubmit={handleInviteMember} className="pt-3 border-t border-[var(--mz-rule)] space-y-2.5">
              <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block">
                Alocar Profissional neste Cliente
              </span>
              <input
                type="email"
                required
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
                placeholder="email-do-membro@agencia.com"
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              />
              <select
                value={inviteRole}
                onChange={(e) => setInviteRole(e.target.value)}
                aria-label="Papel do profissional no workspace"
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              >
                {AGENCY_ROLE_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
              <p className="text-[11px] text-[var(--mz-muted)] leading-snug">
                {AGENCY_ROLE_OPTIONS.find((o) => o.value === inviteRole)?.desc}
              </p>
              <button
                type="submit"
                disabled={inviting}
                className="w-full mz-btn-primary py-2.5 px-4 text-xs font-bold cursor-pointer disabled:opacity-45"
              >
                {inviting ? "Alocando..." : "Conceder Papel neste Cliente"}
              </button>
            </form>
          )}
        </div>
      </div>

      {/* 4. MODELOS DE PLANO REUTILIZÁVEIS ENTRE CLIENTES */}
      <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              4. BIBLIOTECA DE MODELOS DE PLANO REUTILIZÁVEIS
            </span>
            <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Padronize Metodologias Entre Clientes
            </h3>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)]">
              Salve a calibragem de horizontes, cadência, mix Marca/Ativação e metas de um plano validado para aplicá-la em segundos a novos clientes da agência (adaptada automaticamente ao DNA do Negócio e ao Swipe File de cada marca).
            </p>
          </div>

          {activeRootPlanId && (
            <form onSubmit={handleSaveCurrentPlanAsTemplate} className="flex flex-wrap items-center gap-2 shrink-0">
              <input
                type="text"
                required
                value={templateName}
                onChange={(e) => setTemplateName(e.target.value)}
                placeholder="Nome do modelo (ex.: Playbook B2B 5x)"
                className="px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] w-60"
              />
              <button
                type="submit"
                disabled={savingTemplate}
                className="mz-btn-primary py-2.5 px-4 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>{savingTemplate ? "Salvando..." : "Salvar Plano Atual como Modelo"}</span>
              </button>
            </form>
          )}
        </div>

        {templates.length === 0 ? (
          <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
            Nenhum modelo salvo ainda. Abra um cliente com plano ativo e clique em <strong>Salvar Plano Atual como Modelo</strong> acima.
          </div>
        ) : (
          <div className="space-y-3">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="font-bold text-[var(--mz-text)]">Cliente de destino ao aplicar modelo:</span>
              <select
                value={targetApplyTenantId}
                onChange={(e) => setTargetApplyTenantId(Number(e.target.value))}
                aria-label="Selecionar cliente de destino para aplicar modelo"
                className="px-3 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
              >
                {(portfolio?.clients || []).map((c) => (
                  <option key={c.tenant_id} value={c.tenant_id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
              {templates.map((tpl) => (
                <div
                  key={tpl.id}
                  className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col justify-between gap-3"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] inline-flex items-center gap-1">
                        <Layers className="w-3 h-3" />
                        {tpl.config.cadence_per_week || 5}x/sem · Mix {tpl.config.brand_mix_pct || 60}/{100 - (tpl.config.brand_mix_pct || 60)}
                      </span>
                      <button
                        type="button"
                        onClick={() => handleDeleteTemplate(tpl.id)}
                        aria-label={`Excluir modelo ${tpl.name}`}
                        className="text-[var(--mz-muted)] hover:text-rose-700 cursor-pointer"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    <h4 className="text-sm font-bold text-[var(--mz-text)] mt-1">{tpl.name}</h4>
                    <p className="text-[11px] text-[var(--mz-muted)] mt-0.5 line-clamp-2">
                      {tpl.config.primary_objective}
                    </p>
                  </div>

                  <button
                    type="button"
                    disabled={applyingTemplateId === tpl.id || !targetApplyTenantId}
                    onClick={() => handleApplyTemplate(tpl.id)}
                    className="w-full mz-btn-secondary py-2 px-3 text-[11px] font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <span>
                      {applyingTemplateId === tpl.id
                        ? "Gerando 4 Horizontes..."
                        : "Aplicar Modelo no Cliente Destino"}
                    </span>
                    <ArrowRight className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
