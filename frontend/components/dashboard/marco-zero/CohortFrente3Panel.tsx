"use client";

import React, { useEffect, useState } from "react";
import {
  Users,
  Plus,
  CheckCircle2,
  Circle,
  Copy,
  Check,
  Briefcase,
  Calendar,
  ExternalLink,
  Target,
  TrendingUp,
  Award,
  X,
  Send,
} from "lucide-react";

interface CohortMilestones {
  d0_meeting_delivered: boolean;
  d1_first_piece_published: boolean;
  d4_style_memory_active: boolean;
  d7_weekly_report_done: boolean;
  d14_pmf_answered: boolean;
}

interface CohortMember {
  tenant_id: number;
  user_id: number;
  client_name: string;
  business_name: string;
  email: string;
  niche: string;
  social_handle: string;
  plan_tier: string;
  enrolled_at: string;
  notes?: string;
  meeting_status?: string;
  scheduled_at?: string;
  meet_url?: string;
  milestones: CohortMilestones;
}

interface CohortSummary {
  target_size: number;
  enrolled_count: number;
  remaining_slots: number;
  d0_delivered_count: number;
  d0_delivered_rate: number;
  d0_gate_target: number;
  d7_activated_count: number;
  d7_activation_rate: number;
  d7_gate_target: number;
  d14_pmf_answered_count: number;
  pmf_very_disappointed_pct: number;
  pmf_total_responses: number;
  pmf_gate_target: number;
  gate_ready_to_scale: boolean;
  members: CohortMember[];
}

interface Props {
  apiUrl: string;
  getAuthHeaders: () => Record<string, string>;
  onSelectClientSlides: (tenantId: number) => void;
  onClientCreated: () => void;
}

const MILESTONE_COLS: Array<{ key: keyof CohortMilestones; short: string; label: string }> = [
  { key: "d0_meeting_delivered", short: "D+0", label: "Reunião + Slides + 4 PDFs" },
  { key: "d1_first_piece_published", short: "D+1", label: "1ª Peça Publicada" },
  { key: "d4_style_memory_active", short: "D+4", label: "Style Memory + Radar" },
  { key: "d7_weekly_report_done", short: "D+7", label: "Relatório Semanal" },
  { key: "d14_pmf_answered", short: "D+14", label: "PMF Sean Ellis" },
];

export function CohortFrente3Panel({
  apiUrl,
  getAuthHeaders,
  onSelectClientSlides,
  onClientCreated,
}: Props) {
  const [summary, setSummary] = useState<CohortSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal de Cadastro de Novo Piloto
  const [showEnrollModal, setShowEnrollModal] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [inviteModal, setInviteModal] = useState<{
    whatsappText: string;
    tenantId: number;
    businessName: string;
  } | null>(null);
  const [copied, setCopied] = useState(false);

  const [form, setForm] = useState({
    client_name: "",
    business_name: "",
    email: "",
    niche: "Marketing & Gestão",
    social_handle: "",
    plan_tier: "consultoria_anual",
    scheduled_at: "",
    meet_url: "",
    strategist_name: "Igor César · Estrategista Chefe",
    notes: "",
  });

  const loadCohort = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetch(`${apiUrl}/api/consultoria/admin/cohort`, {
        headers: getAuthHeaders(),
      });
      if (!res.ok) throw new Error("Não foi possível carregar o painel da Coorte Piloto.");
      const data = await res.json();
      setSummary(data);
    } catch (err: any) {
      setError(err.message || "Erro ao consultar Coorte Piloto.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCohort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [apiUrl]);

  const handleToggleMilestone = async (
    member: CohortMember,
    key: keyof CohortMilestones
  ) => {
    const nextVal = !member.milestones[key];
    try {
      const res = await fetch(
        `${apiUrl}/api/consultoria/admin/cohort/${member.tenant_id}/milestones`,
        {
          method: "PATCH",
          headers: getAuthHeaders(),
          body: JSON.stringify({ [key]: nextVal }),
        }
      );
      if (!res.ok) throw new Error("Falha ao atualizar marco.");
      const data = await res.json();
      if (data.summary) {
        setSummary((prev) =>
          prev
            ? {
                ...data.summary,
                members: data.summary.members.map((m: CohortMember) => {
                  const old = prev.members.find((o) => o.tenant_id === m.tenant_id);
                  return {
                    ...m,
                    meeting_status: old?.meeting_status,
                    scheduled_at: old?.scheduled_at,
                    meet_url: old?.meet_url,
                  };
                }),
              }
            : data.summary
        );
      } else {
        loadCohort();
      }
    } catch (err: any) {
      alert(err.message || "Erro ao atualizar marco.");
    }
  };

  const handleEnrollSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setSubmitting(true);
      const res = await fetch(`${apiUrl}/api/consultoria/admin/cohort/enroll`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          client_name: form.client_name.trim(),
          business_name: form.business_name.trim(),
          email: form.email.trim().toLowerCase(),
          niche: form.niche.trim() || "Marketing & Gestão",
          social_handle: form.social_handle.trim(),
          plan_tier: form.plan_tier,
          scheduled_at: form.scheduled_at.trim() || undefined,
          meet_url: form.meet_url.trim() || undefined,
          strategist_name: form.strategist_name.trim() || undefined,
          notes: form.notes.trim() || undefined,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Falha ao matricular cliente piloto.");

      setShowEnrollModal(false);
      setForm({
        client_name: "",
        business_name: "",
        email: "",
        niche: "Marketing & Gestão",
        social_handle: "",
        plan_tier: "consultoria_anual",
        scheduled_at: "",
        meet_url: "",
        strategist_name: "Igor César · Estrategista Chefe",
        notes: "",
      });
      setInviteModal({
        whatsappText: data.whatsapp_invite_text,
        tenantId: data.tenant_id,
        businessName: data.member?.business_name || "Novo Cliente",
      });
      onClientCreated();
      loadCohort();
    } catch (err: any) {
      alert(err.message || "Erro ao cadastrar cliente piloto.");
    } finally {
      setSubmitting(false);
    }
  };

  const copyInvite = async () => {
    if (!inviteModal) return;
    await navigator.clipboard.writeText(inviteModal.whatsappText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="p-8 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 text-center text-xs text-[#6E5D4F]">
        Carregando painel operacional da Coorte Piloto (Frente 3)...
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="p-6 rounded-3xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
        {error || "Erro ao carregar Coorte Piloto."}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Cabeçalho da Frente 3 */}
      <div className="p-6 rounded-3xl bg-[#261810] text-[#FAF8F4] border border-[#C7A96F]/45 shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
            FRENTE 3 · OPERAÇÃO DA COORTE PILOTO (10 PRIMEIROS CLIENTES)
          </div>
          <h2 className="font-abhaya text-2xl sm:text-3xl font-bold">
            Gestão de Consultorias &amp; Gate de Escala (PMF ≥ 40%)
          </h2>
          <p className="text-xs text-[#FAF8F4]/75 max-w-2xl">
            Cadastre cada cliente em 1 clique (cria acesso + libera Consultoria Anual de R$ 597/ano
            + agenda a reunião + compila os 4 Dossiês e 10 Slides) e acompanhe os 5 marcos D+0 a D+14.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowEnrollModal(true)}
          className="shrink-0 px-5 py-3 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all cursor-pointer shadow-md"
        >
          <Plus className="w-4 h-4" />
          Cadastrar Cliente Piloto / Consultoria
        </button>
      </div>

      {/* 4 KPIs do Gate Go / No-Go */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
          <div className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] flex items-center gap-1.5">
            <Users className="w-3.5 h-3.5 text-[#8A6832]" /> Coorte Piloto
          </div>
          <div className="font-mono text-2xl font-bold text-[#090909]">
            {summary.enrolled_count} <span className="text-sm text-[#6E5D4F]">/ {summary.target_size}</span>
          </div>
          <div className="text-[11px] text-[#6E5D4F]">
            {summary.remaining_slots > 0
              ? `Faltam ${summary.remaining_slots} vagas na coorte`
              : "Coorte de 10 clientes completa"}
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
          <div className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] flex items-center gap-1.5">
            <Award className="w-3.5 h-3.5 text-[#8A6832]" /> Entrega D+0 (4 PDFs)
          </div>
          <div className="font-mono text-2xl font-bold text-[#090909]">
            {summary.d0_delivered_rate}%
          </div>
          <div className="text-[11px] text-[#6E5D4F]">
            Meta gate: ≥ {summary.d0_gate_target}% ({summary.d0_delivered_count} entregues)
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
          <div className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] flex items-center gap-1.5">
            <TrendingUp className="w-3.5 h-3.5 text-[#8A6832]" /> Ativação D+7
          </div>
          <div className="font-mono text-2xl font-bold text-[#090909]">
            {summary.d7_activation_rate}%
          </div>
          <div className="text-[11px] text-[#6E5D4F]">
            Meta gate: ≥ {summary.d7_gate_target}% ({summary.d7_activated_count} ativos)
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
          <div className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] flex items-center gap-1.5">
            <Target className="w-3.5 h-3.5 text-[#8A6832]" /> PMF Sean Ellis
          </div>
          <div className="font-mono text-2xl font-bold text-[#090909]">
            {summary.pmf_very_disappointed_pct}%
          </div>
          <div className="text-[11px] text-[#6E5D4F]">
            Meta gate: ≥ {summary.pmf_gate_target}% ({summary.pmf_total_responses} resp.)
          </div>
        </div>
      </div>

      {/* Tabela Interativa de Pilotos */}
      <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 overflow-hidden shadow-sm">
        <div className="p-5 border-b border-[#3E2B1E]/10 flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-[#261810]">
              Cadência de 14 Dias por Cliente da Coorte
            </h3>
            <p className="text-[11px] text-[#6E5D4F]">
              Clique nos marcos D+0 a D+14 conforme avançar com cada cliente no WhatsApp e nas reuniões.
            </p>
          </div>
          <span
            className={`px-3 py-1 rounded-full font-mono text-[10px] font-bold uppercase ${
              summary.gate_ready_to_scale
                ? "bg-emerald-100 text-emerald-800"
                : "bg-[#FAF8F4] text-[#8A6832] border border-[#C7A96F]/40"
            }`}
          >
            {summary.gate_ready_to_scale ? "Gate Escala Liberado" : "Coorte em Execução"}
          </span>
        </div>

        {summary.members.length === 0 ? (
          <div className="p-10 text-center space-y-3">
            <Briefcase className="w-7 h-7 text-[#8A6832] mx-auto opacity-80" />
            <div className="text-sm font-bold text-[#261810]">
              Nenhum cliente matriculado na Coorte Piloto ainda
            </div>
            <p className="text-xs text-[#6E5D4F] max-w-md mx-auto">
              Clique no botão <strong>“Cadastrar Cliente Piloto / Consultoria”</strong> acima para
              onboarding em 1 clique do seu 1º cliente (já gera login, ativa o pacote anual, agenda
              o Meet e monta o texto de boas-vindas do WhatsApp).
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-[#FAF8F4] border-b border-[#3E2B1E]/10 font-mono text-[10px] uppercase text-[#6E5D4F]">
                  <th className="py-3.5 px-4">Cliente &amp; Marca</th>
                  <th className="py-3.5 px-3">Oferta</th>
                  <th className="py-3.5 px-3">Reunião</th>
                  {MILESTONE_COLS.map((col) => (
                    <th key={col.key} className="py-3.5 px-2 text-center" title={col.label}>
                      {col.short}
                    </th>
                  ))}
                  <th className="py-3.5 px-4 text-right">Ação</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#3E2B1E]/10">
                {summary.members.map((m) => (
                  <tr key={m.tenant_id} className="hover:bg-[#FAF8F4]/60 transition-colors">
                    <td className="py-3.5 px-4">
                      <div className="font-bold text-[#261810]">{m.business_name}</div>
                      <div className="text-[11px] text-[#6E5D4F]">
                        {m.client_name} · {m.niche}
                      </div>
                      <div className="font-mono text-[10px] text-[#8A6832]">{m.email}</div>
                    </td>
                    <td className="py-3.5 px-3">
                      <span className="px-2.5 py-1 rounded-full bg-[#C7A96F]/18 text-[#8A6832] font-mono text-[10px] font-bold">
                        {m.plan_tier === "partner"
                          ? "Partner · R$ 1.497/ano"
                          : m.plan_tier === "pro"
                          ? "Pro · R$ 247/ano"
                          : "Consultoria · R$ 597/ano"}
                      </span>
                    </td>
                    <td className="py-3.5 px-3 text-[11px] text-[#6E5D4F]">
                      <div className="flex items-center gap-1">
                        <Calendar className="w-3 h-3 text-[#8A6832]" />
                        <span>{m.scheduled_at || "A agendar"}</span>
                      </div>
                      {m.meet_url && (
                        <a
                          href={m.meet_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-[10px] text-[#8A6832] underline inline-flex items-center gap-0.5 mt-0.5"
                        >
                          Sala Meet <ExternalLink className="w-2.5 h-2.5" />
                        </a>
                      )}
                    </td>
                    {MILESTONE_COLS.map((col) => {
                      const done = Boolean(m.milestones?.[col.key]);
                      return (
                        <td key={col.key} className="py-3.5 px-2 text-center">
                          <button
                            type="button"
                            onClick={() => handleToggleMilestone(m, col.key)}
                            title={`${col.short}: ${col.label}`}
                            className="p-1.5 rounded-full hover:bg-[#3E2B1E]/8 transition-colors cursor-pointer"
                          >
                            {done ? (
                              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                            ) : (
                              <Circle className="w-4 h-4 text-[#3E2B1E]/25" />
                            )}
                          </button>
                        </td>
                      );
                    })}
                    <td className="py-3.5 px-4 text-right">
                      <button
                        type="button"
                        onClick={() => onSelectClientSlides(m.tenant_id)}
                        className="px-3.5 py-2 rounded-full bg-[#261810] hover:bg-[#3E2B1E] text-[#FAF8F4] text-[11px] font-bold inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        <Briefcase className="w-3 h-3 text-[#C7A96F]" />
                        Abrir Slides
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal: Cadastrar Novo Piloto / Cliente de Consultoria */}
      {showEnrollModal && (
        <div className="fixed inset-0 z-50 bg-[#090909]/65 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <form
            onSubmit={handleEnrollSubmit}
            className="bg-[#FFFFFF] w-full max-w-xl rounded-3xl border border-[#3E2B1E]/15 p-6 sm:p-7 shadow-2xl space-y-5 my-8"
          >
            <div className="flex items-start justify-between gap-3 border-b border-[#3E2B1E]/10 pb-4">
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-bold">
                  FRENTE 3 · ONBOARDING EM 1 CLIQUE
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[#090909] mt-0.5">
                  Cadastrar Cliente Piloto / Consultoria
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setShowEnrollModal(false)}
                className="p-2 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 text-xs">
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Nome do Cliente *
                </label>
                <input
                  required
                  type="text"
                  value={form.client_name}
                  onChange={(e) => setForm((p) => ({ ...p, client_name: e.target.value }))}
                  placeholder="Ex.: Dra. Camila Ferreira"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Nome da Marca / Empresa *
                </label>
                <input
                  required
                  type="text"
                  value={form.business_name}
                  onChange={(e) => setForm((p) => ({ ...p, business_name: e.target.value }))}
                  placeholder="Ex.: Instituto Camila Ferreira"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  E-mail de Acesso *
                </label>
                <input
                  required
                  type="email"
                  value={form.email}
                  onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))}
                  placeholder="cliente@empresa.com.br"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Nicho de Mercado *
                </label>
                <input
                  required
                  type="text"
                  value={form.niche}
                  onChange={(e) => setForm((p) => ({ ...p, niche: e.target.value }))}
                  placeholder="Ex.: Marketing & Gestão"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  @Instagram / Handle
                </label>
                <input
                  type="text"
                  value={form.social_handle}
                  onChange={(e) => setForm((p) => ({ ...p, social_handle: e.target.value }))}
                  placeholder="@perfil_do_cliente"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Pacote Contratado
                </label>
                <select
                  value={form.plan_tier}
                  onChange={(e) => setForm((p) => ({ ...p, plan_tier: e.target.value }))}
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                >
                  <option value="consultoria_anual">Consultoria Anual (R$ 597/ano · Foco Principal)</option>
                  <option value="partner">Consultoria &amp; Partner (R$ 1.497/ano · White-Label)</option>
                  <option value="pro">Assinatura Software Pro (R$ 247/ano · Swipe Limitado)</option>
                </select>
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Data &amp; Hora da Reunião
                </label>
                <input
                  type="text"
                  value={form.scheduled_at}
                  onChange={(e) => setForm((p) => ({ ...p, scheduled_at: e.target.value }))}
                  placeholder="Ex.: 28/11/2026 às 15:00"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[#6E5D4F] font-semibold mb-1">
                  Link do Google Meet
                </label>
                <input
                  type="url"
                  value={form.meet_url}
                  onChange={(e) => setForm((p) => ({ ...p, meet_url: e.target.value }))}
                  placeholder="https://meet.google.com/..."
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15"
                />
              </div>
            </div>

            <div className="pt-3 border-t border-[#3E2B1E]/10 flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowEnrollModal(false)}
                className="px-4 py-2.5 rounded-full bg-[#FAF8F4] text-[#261810] text-xs font-semibold border border-[#3E2B1E]/15 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="px-5 py-2.5 rounded-full bg-[#8A6832] hover:bg-[#6E5D4F] disabled:opacity-60 text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Send className="w-3.5 h-3.5" />
                {submitting ? "Criando ambiente..." : "Criar Acesso & Gerar 4 Dossiês"}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Modal: Convite Pronto para WhatsApp após Cadastro */}
      {inviteModal && (
        <div className="fixed inset-0 z-50 bg-[#090909]/65 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#FFFFFF] w-full max-w-lg rounded-3xl border border-[#3E2B1E]/15 p-6 sm:p-7 shadow-2xl space-y-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-emerald-700 font-bold">
                  CLIENTE MATRICULADO COM SUCESSO
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[#090909] mt-0.5">
                  Convite Pronto · {inviteModal.businessName}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setInviteModal(null)}
                className="p-2 rounded-full bg-[#FAF8F4] text-[#261810] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <pre className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 text-xs text-[#261810] whitespace-pre-wrap font-sans leading-relaxed">
              {inviteModal.whatsappText}
            </pre>

            <div className="flex flex-wrap items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={copyInvite}
                className="px-4 py-2.5 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] text-xs font-bold border border-[#3E2B1E]/15 inline-flex items-center gap-1.5 cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? "Copiado!" : "Copiar para WhatsApp"}
              </button>
              <button
                type="button"
                onClick={() => {
                  const tid = inviteModal.tenantId;
                  setInviteModal(null);
                  onSelectClientSlides(tid);
                }}
                className="px-5 py-2.5 rounded-full bg-[#261810] hover:bg-[#3E2B1E] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Briefcase className="w-3.5 h-3.5 text-[#C7A96F]" />
                Abrir Slides deste Cliente
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
