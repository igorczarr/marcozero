"use client";

import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Clock,
  AlertTriangle,
  HelpCircle,
  XCircle,
  Copy,
  Check,
  Send,
  Calendar,
  ChevronRight,
  ExternalLink,
  ShieldAlert,
  ArrowRight,
  FileText,
  BadgeCheck,
  RotateCcw,
} from "lucide-react";
import Link from "next/link";

export function CentralDashboard({ onUpdateStatus }: { onUpdateStatus?: () => void }) {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [copiedResource, setCopiedResource] = useState(false);

  // Modais de interação
  const [showHelpModal, setShowHelpModal] = useState(false);
  const [helpMessage, setHelpMessage] = useState("");
  const [helpSending, setHelpSending] = useState(false);
  const [helpTicketCreated, setHelpTicketCreated] = useState<number | null>(null);

  const [showDismissModal, setShowDismissModal] = useState(false);
  const [dismissReason, setDismissReason] = useState("");
  const [dismissSubmitting, setDismissSubmitting] = useState(false);

  const [showCompleteModal, setShowCompleteModal] = useState(false);
  const [completionEvidence, setCompletionEvidence] = useState("");
  const [completionUrl, setCompletionUrl] = useState("");
  const [completeSubmitting, setCompleteSubmitting] = useState(false);

  const [showSnoozeModal, setShowSnoozeModal] = useState(false);
  const [snoozeDays, setSnoozeDays] = useState(1);

  const fetchToday = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/today`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (res.ok) {
        const json = await res.json();
        setData(json);
      }
    } catch (err) {
      console.error("Erro ao checar plano da Central Orion:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchToday();
  }, []);

  const handleAction = async (action: string, payload?: any) => {
    if (!data?.current?.id) return;
    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/missions/${data.current.id}/${action}`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: payload ? JSON.stringify(payload) : undefined,
      });

      if (res.ok) {
        await fetchToday();
        if (onUpdateStatus) onUpdateStatus();
      }
    } catch (err) {
      console.error(`Erro ao executar ação ${action}:`, err);
    }
  };

  const handleToggleChecklistStep = async (stepIndex: number) => {
    if (!data?.current?.id) return;
    const currentList: boolean[] = Array.isArray(data.current.checklist_state)
      ? [...data.current.checklist_state]
      : [];

    while (currentList.length < (data.current.instructions?.length || 0)) {
      currentList.push(false);
    }

    currentList[stepIndex] = !currentList[stepIndex];

    // Atualização otimista
    setData((prev: any) => ({
      ...prev,
      current: {
        ...prev.current,
        checklist_state: currentList,
        status: prev.current.status === "CURRENT" ? "IN_PROGRESS" : prev.current.status,
      },
    }));

    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      await fetch(`${API_URL}/api/central/missions/${data.current.id}/checklist`, {
        method: "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ checklist: currentList }),
      });
    } catch (err) {
      console.error("Erro ao salvar progresso do checklist:", err);
    }
  };

  const handleCopyResource = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedResource(true);
    setTimeout(() => setCopiedResource(false), 2500);
  };

  const handleSendHelpTicket = async () => {
    if (!helpMessage.trim() || !data?.current?.id) return;
    try {
      setHelpSending(true);
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/missions/${data.current.id}/help`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: helpMessage.trim() }),
      });

      if (res.ok) {
        const json = await res.json();
        setHelpTicketCreated(json.support_request_id || 1);
        setHelpMessage("");
      }
    } catch (err) {
      console.error("Erro ao enviar pedido de ajuda:", err);
    } finally {
      setHelpSending(false);
    }
  };

  const handleDismissSubmit = async () => {
    if (!dismissReason.trim() || dismissReason.trim().length < 5) {
      alert("Por favor, conte em poucas palavras por que isso não se aplica (mínimo 5 caracteres).");
      return;
    }
    try {
      setDismissSubmitting(true);
      await handleAction("not-applicable", { reason: dismissReason.trim() });
      setShowDismissModal(false);
      setDismissReason("");
    } finally {
      setDismissSubmitting(false);
    }
  };

  const handleCompleteSubmit = async () => {
    try {
      setCompleteSubmitting(true);
      await handleAction("complete", {
        note: completionEvidence.trim(),
        evidence_url: completionUrl.trim(),
        create_asset: true,
      });
      setShowCompleteModal(false);
      setCompletionEvidence("");
      setCompletionUrl("");
    } finally {
      setCompleteSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="w-12 h-12 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center bg-[#0B101E] border border-red-500/30 rounded-2xl p-8">
        <ShieldAlert className="w-12 h-12 text-red-400 mx-auto mb-4" />
        <h3 className="text-xl font-bold text-white mb-2">Falha temporária ao carregar a Central</h3>
        <p className="text-sm text-[#9CA3AF] mb-6">Não foi possível carregar os dados no momento.</p>
        <button
          onClick={fetchToday}
          className="px-6 py-2.5 bg-[#C5A059] text-black font-bold rounded-xl text-sm"
        >
          Tentar novamente
        </button>
      </div>
    );
  }

  const { current, interface_state, tenant_activated } = data;

  return (
    <div className="max-w-6xl mx-auto pb-20 px-2 sm:px-4">
      {/* Cabeçalho de Identificação & Boas-Vindas */}
      <header className="mb-8">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-xs font-semibold uppercase tracking-widest text-[#C5A059]">
            <span>Operação Comercial</span>
            <span>·</span>
            <span>{data.greeting.marca}</span>
          </div>

          {tenant_activated && (
            <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-emerald-500/10 border border-emerald-500/30 rounded-full text-xs font-semibold text-emerald-400">
              <BadgeCheck className="w-3.5 h-3.5" />
              <span>Conta Ativada</span>
            </div>
          )}
        </div>

        <h1 className="text-3xl sm:text-4xl font-playfair font-bold text-[#F5F5F0] mb-2 tracking-tight">
          {data.greeting.period}, {data.greeting.nome}.
        </h1>
        <p className="text-base sm:text-lg text-[#9CA3AF]">
          Sua presença digital em execução guiada para{" "}
          <span className="text-[#C5A059] font-medium">{data.greeting.marca}</span>.
        </p>
      </header>

      {/* ESTADO 1: PRIMEIRO ACESSO - Mensagem de Boas-Vindas à Execução */}
      {interface_state === "primeiro_acesso" && (
        <div className="bg-gradient-to-r from-[#162032] to-[#0B101E] border border-[#C5A059]/40 rounded-2xl p-6 sm:p-8 mb-8 shadow-xl">
          <div className="flex items-start gap-4">
            <div className="w-10 h-10 rounded-xl bg-[#C5A059]/20 border border-[#C5A059]/40 flex items-center justify-center shrink-0 text-[#C5A059] mt-1">
              <BadgeCheck className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white mb-1">
                Sua Primeira Vitória começa aqui
              </h2>
              <p className="text-xs sm:text-sm text-[#CBD5E1] leading-relaxed">
                Menos conteúdo para memorizar, mais resultado aplicado ao seu negócio. A missão abaixo é o primeiro passo para alinhar a presença da sua marca. Execute-a em poucos minutos.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ESTADO 6: SEM TAREFAS NO DIA - Revisão ou espera ativa (sem fabricar trabalho) */}
      {interface_state === "sem_tarefas_no_dia" && !current && (
        <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-8 sm:p-12 mb-8 text-center shadow-xl">
          <div className="w-16 h-16 bg-[#162032] border border-[#C5A059]/30 rounded-2xl flex items-center justify-center mx-auto mb-6 text-[#C5A059]">
            <Calendar className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-bold font-playfair text-white mb-2">
            Prioridades da Semana Concluídas
          </h2>
          <p className="text-sm text-[#9CA3AF] max-w-md mx-auto leading-relaxed mb-6">
            Você finalizou as ações planejadas para este período. Sem fabricar trabalho extra desnecessário: agora é o momento de observar os contatos e deixar as melhorias maturarem.
          </p>
          <div className="flex flex-wrap justify-center gap-3">
            <Link
              href="/dashboard/plano"
              className="px-5 py-2.5 bg-[#162032] hover:bg-[#1E293B] text-white text-xs sm:text-sm font-semibold rounded-xl border border-[#1E293B] transition-colors"
            >
              Ver próximas etapas no Plano
            </Link>
            <Link
              href="/dashboard/pagina"
              className="px-5 py-2.5 bg-[#162032] hover:bg-[#1E293B] text-white text-xs sm:text-sm font-semibold rounded-xl border border-[#1E293B] transition-colors"
            >
              Conferir sua Sua Página
            </Link>
          </div>
        </div>
      )}

      {/* ESTADO 3: CONCLUÍDO - Ciclo de 30 dias finalizado com sucesso */}
      {interface_state === "concluido" && !current && (
        <div className="bg-[#0B101E] border border-emerald-500/30 rounded-2xl p-8 sm:p-12 mb-8 text-center shadow-xl shadow-emerald-500/5">
          <div className="w-16 h-16 bg-emerald-500/10 border border-emerald-500/30 rounded-2xl flex items-center justify-center mx-auto mb-6 text-emerald-400">
            <CheckCircle2 className="w-8 h-8" />
          </div>
          <h2 className="text-3xl font-bold font-playfair text-white mb-2">
            Primeiro Ciclo Concluído com Sucesso!
          </h2>
          <p className="text-sm text-[#9CA3AF] max-w-lg mx-auto leading-relaxed mb-6">
            Parabéns! Sua marca percorreu todas as etapas da fundação: oferta, proposta, diferenciais, FAQ e medição. Sua presença digital agora possui método e consistência.
          </p>
          <Link
            href="/dashboard/plano"
            className="px-6 py-3 bg-[#C5A059] text-black font-bold rounded-xl text-sm hover:bg-[#D6B570] transition-all inline-block"
          >
            Revisar marcos e resultados
          </Link>
        </div>
      )}

      {/* BLOCO DA MISSÃO EM FOCO (ESTADOS: primeiro_acesso, em_andamento, bloqueado) */}
      {current && (
        <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 sm:p-8 mb-8 shadow-2xl relative overflow-hidden">
          {/* Barra superior de status da missão */}
          <div className="flex flex-wrap items-center justify-between gap-3 mb-6 pb-6 border-b border-[#1E293B]">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#C5A059] animate-pulse"></span>
              <span className="text-xs font-bold text-[#C5A059] uppercase tracking-wider">
                Prioridade em Foco
              </span>
              <span className="text-xs text-[#64748B]">·</span>
              <span className="text-xs text-[#9CA3AF] font-medium capitalize">
                {current.area} (Semana {current.week})
              </span>
            </div>

            <div className="flex items-center gap-3 text-xs text-[#9CA3AF]">
              <span className="flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-[#C5A059]" />
                ~{current.estimated_minutes} min
              </span>
              {current.status === "IN_PROGRESS" && (
                <span className="px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/30 text-blue-400 font-bold uppercase text-[10px]">
                  Em Execução
                </span>
              )}
            </div>
          </div>

          {/* Título & Contexto */}
          <h2 className="text-2xl sm:text-3xl font-bold font-playfair text-white mb-4 leading-tight">
            {current.title}
          </h2>

          <div className="bg-[#162032]/60 border border-[#1E293B] rounded-xl p-5 sm:p-6 mb-6">
            <h3 className="text-xs uppercase tracking-widest text-[#C5A059] font-bold mb-2">
              Por que isso importa para sua marca?
            </h3>
            <p className="text-sm sm:text-base text-[#CBD5E1] leading-relaxed">
              {current.context}
            </p>
          </div>

          {/* Checklist Interativo dos Passos (Spec: passos 3-7 com checklist salvo) */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xs uppercase tracking-widest text-[#9CA3AF] font-bold">
                Passo a Passo de Execução
              </h3>
              <span className="text-xs text-[#64748B]">
                {Array.isArray(current.checklist_state)
                  ? `${current.checklist_state.filter(Boolean).length}/${current.instructions?.length || 0} feitos`
                  : `0/${current.instructions?.length || 0}`}
              </span>
            </div>

            <div className="space-y-3">
              {current.instructions?.map((inst: string, i: number) => {
                const isChecked = Boolean(current.checklist_state?.[i]);
                return (
                  <label
                    key={i}
                    onClick={() => handleToggleChecklistStep(i)}
                    className={`flex items-start gap-3.5 p-4 rounded-xl border transition-all cursor-pointer select-none ${
                      isChecked
                        ? "bg-[#111827]/40 border-emerald-500/20 text-[#64748B]"
                        : "bg-[#162032]/40 border-[#1E293B] text-[#F8FAFC] hover:border-[#C5A059]/40"
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={isChecked}
                      onChange={() => {}}
                      className="mt-1 w-4 h-4 rounded border-[#1E293B] text-[#C5A059] focus:ring-[#C5A059] bg-[#0B101E]"
                    />
                    <div className="flex-1 text-sm sm:text-base leading-relaxed">
                      <span className={isChecked ? "line-through" : ""}>
                        {inst}
                      </span>
                    </div>
                  </label>
                );
              })}
            </div>
          </div>

          {/* Recurso Prático (Modelo ou Checklist para copiar) */}
          {current.resource && current.resource.body && (
            <div className="bg-[#111827] border border-[#1E293B] rounded-xl p-5 sm:p-6 mb-8">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs uppercase tracking-wider font-bold text-[#C5A059]">
                  Recurso: {current.resource.title || "Modelo de Apoio"}
                </span>
                <button
                  onClick={() => handleCopyResource(current.resource.body)}
                  className="flex items-center gap-1.5 px-3 py-1 bg-[#162032] hover:bg-[#1E293B] text-[#CBD5E1] text-xs font-semibold rounded-lg border border-[#1E293B] transition-colors"
                >
                  {copiedResource ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                      <span className="text-emerald-400">Copiado!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5 text-[#C5A059]" />
                      <span>Copiar texto</span>
                    </>
                  )}
                </button>
              </div>

              <pre className="text-xs sm:text-sm text-[#CBD5E1] whitespace-pre-wrap font-sans bg-[#0B101E] p-4 rounded-lg border border-[#1E293B] leading-relaxed overflow-x-auto">
                {current.resource.body}
              </pre>
            </div>
          )}

          {/* Resultado Esperado */}
          {current.expected_result && (
            <div className="mb-8 p-4 bg-[#162032]/30 border border-[#1E293B] rounded-xl flex items-start gap-3">
              <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <span className="text-xs font-bold text-white block mb-0.5">
                  Critério de Conclusão:
                </span>
                <p className="text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
                  {current.completion || current.expected_result}
                </p>
              </div>
            </div>
          )}

          {/* AS TRÊS AÇÕES EM DESTAQUE (Spec §6.2) */}
          <div className="pt-6 border-t border-[#1E293B] flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
            {/* Ação 1: Primária */}
            {current.status === "PLANNED" || current.status === "CURRENT" ? (
              <button
                onClick={() => handleAction("start")}
                className="w-full sm:w-auto px-8 py-4 bg-gradient-to-r from-[#C5A059] to-[#E5C378] hover:from-[#B8934B] hover:to-[#D4B267] text-[#050811] font-bold text-sm sm:text-base rounded-xl transition-all shadow-lg shadow-[#C5A059]/20 flex items-center justify-center gap-2"
              >
                <span>Entendi e vou executar</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            ) : (
              <button
                onClick={() => setShowCompleteModal(true)}
                className="w-full sm:w-auto px-8 py-4 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm sm:text-base rounded-xl transition-all shadow-lg shadow-emerald-600/20 flex items-center justify-center gap-2"
              >
                <CheckCircle2 className="w-5 h-5" />
                <span>Concluir e salvar entrega</span>
              </button>
            )}

            {/* Ações 2 & 3: Secundárias */}
            <div className="flex items-center gap-2 sm:gap-3 w-full sm:w-auto">
              <button
                onClick={() => setShowHelpModal(true)}
                className="flex-1 sm:flex-initial px-4 py-3 bg-[#162032] hover:bg-[#1E293B] text-[#CBD5E1] font-semibold text-xs sm:text-sm rounded-xl border border-[#1E293B] transition-colors flex items-center justify-center gap-2"
              >
                <HelpCircle className="w-4 h-4 text-[#C5A059]" />
                <span>Preciso de ajuda</span>
              </button>

              <button
                onClick={() => setShowDismissModal(true)}
                className="flex-1 sm:flex-initial px-4 py-3 bg-transparent hover:bg-neutral-800/40 text-[#9CA3AF] hover:text-[#CBD5E1] font-medium text-xs sm:text-sm rounded-xl border border-[#1E293B] transition-colors flex items-center justify-center gap-1.5"
              >
                <XCircle className="w-4 h-4 text-[#64748B]" />
                <span className="truncate">Não se aplica</span>
              </button>

              <button
                onClick={() => setShowSnoozeModal(true)}
                title="Adiar missão para depois"
                className="px-3 py-3 bg-transparent hover:bg-neutral-800/40 text-[#64748B] hover:text-[#CBD5E1] rounded-xl border border-[#1E293B] transition-colors flex items-center justify-center"
              >
                <Clock className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ESTADO 4: BLOQUEADO (Card de alerta se houver missões travadas) */}
      {data.attention && data.attention.length > 0 && (
        <div className="mb-8 border border-amber-500/30 bg-amber-500/5 rounded-2xl p-6">
          <h3 className="text-sm font-bold text-amber-400 uppercase tracking-widest mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            Atenção: Missões Bloqueadas
          </h3>
          <div className="space-y-3">
            {data.attention.map((m: any) => (
              <div
                key={m.id}
                className="bg-[#0B101E] border border-amber-500/20 p-4 rounded-xl flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4"
              >
                <div>
                  <h4 className="text-white font-bold text-sm">{m.title}</h4>
                  <p className="text-xs text-amber-300 mt-1">
                    Motivo: {m.blocker_label || m.blocker_code} {m.blocker_note && `(${m.blocker_note})`}
                  </p>
                </div>
                <button
                  onClick={async () => {
                    const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
                    const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
                    await fetch(`${API_URL}/api/central/missions/${m.id}/reopen`, {
                      method: "POST",
                      headers: { Authorization: `Bearer ${token}` },
                    });
                    fetchToday();
                  }}
                  className="px-4 py-2 bg-[#162032] hover:bg-[#C5A059] hover:text-black text-white text-xs font-bold rounded-lg border border-[#1E293B] transition-all flex items-center gap-1.5"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  <span>Retomar missão</span>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* VITRINE DE ATIVOS DURÁVEIS (Spec §7, §12.1) */}
      {data.assets && data.assets.length > 0 && (
        <div className="mb-8 bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 sm:p-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-[#C5A059]" />
                Ativos Gerados da sua Marca
              </h3>
              <p className="text-xs text-[#9CA3AF] mt-0.5">
                Entregas concretas que permanecem no seu negócio após cada missão.
              </p>
            </div>
            <span className="text-xs font-bold text-[#C5A059] bg-[#C5A059]/10 px-2.5 py-1 rounded-full border border-[#C5A059]/20">
              {data.assets.length} ativos
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {data.assets.slice(0, 4).map((asset: any) => (
              <div
                key={asset.id}
                className="bg-[#111827] border border-[#1E293B] p-4 rounded-xl flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-[#C5A059] bg-[#C5A059]/10 px-2 py-0.5 rounded">
                      {asset.asset_type}
                    </span>
                    <span className="text-[10px] text-[#64748B]">v{asset.version}</span>
                  </div>
                  <h4 className="text-sm font-bold text-white mb-1 line-clamp-1">
                    {asset.title}
                  </h4>
                  <p className="text-xs text-[#9CA3AF] line-clamp-2 leading-relaxed">
                    {asset.content}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* MÉTRICAS & PROGRESO REAL (Semana & Ciclo) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-6">
        <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-bold text-[#9CA3AF] uppercase tracking-wider">
              Semana Atual ({data.week.number} de 4)
            </span>
            <span className="text-xs font-bold text-[#C5A059]">
              {data.week.done}/{data.week.total} concluídas
            </span>
          </div>
          <div className="w-full bg-[#111827] h-3 rounded-full overflow-hidden border border-[#1E293B] mb-2">
            <div
              className="bg-gradient-to-r from-[#C5A059] to-[#E5C378] h-full rounded-full transition-all duration-500"
              style={{
                width: `${data.week.total > 0 ? (data.week.done / data.week.total) * 100 : 0}%`,
              }}
            />
          </div>
          <p className="text-[11px] text-[#64748B]">
            Cadência equilibrada: 3 a 5 missões curtas por semana.
          </p>
        </div>

        <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-bold text-[#9CA3AF] uppercase tracking-wider">
              Ciclo de Fundação (Dia {data.cycle.day} de 30)
            </span>
            <span className="text-xs font-bold text-emerald-400">
              {data.progress.percent}%
            </span>
          </div>
          <div className="w-full bg-[#111827] h-3 rounded-full overflow-hidden border border-[#1E293B] mb-2">
            <div
              className="bg-emerald-500 h-full rounded-full transition-all duration-500"
              style={{ width: `${data.progress.percent}%` }}
            />
          </div>
          <p className="text-[11px] text-[#64748B]">
            Progresso real medido por entregas verificáveis.
          </p>
        </div>
      </div>

      {/* ============================================================== */}
      {/* MODAL 1: PRECISO DE AJUDA & TICKET COM CONTEXTO (Spec §6.2)   */}
      {/* ============================================================== */}
      {showHelpModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl max-w-lg w-full p-6 sm:p-8 shadow-2xl animate-fade-in-up">
            <div className="flex items-center justify-between mb-4 pb-4 border-b border-[#1E293B]">
              <div className="flex items-center gap-2 text-[#C5A059]">
                <HelpCircle className="w-5 h-5" />
                <h3 className="font-bold text-white text-base">Ajuda Contextual da Missão</h3>
              </div>
              <button
                onClick={() => {
                  setShowHelpModal(false);
                  setHelpTicketCreated(null);
                }}
                className="text-[#9CA3AF] hover:text-white"
              >
                ✕
              </button>
            </div>

            {/* Dicas e Exemplos */}
            {current?.help && (
              <div className="mb-6 space-y-4">
                {current.help.example && (
                  <div className="bg-[#111827] border border-[#1E293B] p-4 rounded-xl">
                    <span className="text-xs font-bold text-[#C5A059] block mb-1">
                      Exemplo Prático:
                    </span>
                    <p className="text-xs sm:text-sm text-[#CBD5E1] leading-relaxed">
                      {current.help.example}
                    </p>
                  </div>
                )}

                {current.help.tips && current.help.tips.length > 0 && (
                  <div className="bg-[#111827] border border-[#1E293B] p-4 rounded-xl">
                    <span className="text-xs font-bold text-[#C5A059] block mb-2">
                      Dicas para Execução:
                    </span>
                    <ul className="text-xs text-[#CBD5E1] space-y-2 list-disc list-inside">
                      {current.help.tips.map((tip: string, idx: number) => (
                        <li key={idx}>{tip}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Chamado de Suporte com Contexto Pré-Anexado */}
            <div className="pt-4 border-t border-[#1E293B]">
              <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-2">
                Ainda com dúvidas? Fale com nossa equipe
              </h4>
              <p className="text-xs text-[#9CA3AF] mb-3 leading-relaxed">
                Nossa equipe receberá sua dúvida com a missão e os dados do seu alinhamento já anexados automaticamente.
              </p>

              {helpTicketCreated ? (
                <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 rounded-xl text-emerald-400 text-xs">
                  ✅ Chamado #{helpTicketCreated} aberto com sucesso! Nossa equipe entrará em contato em breve.
                </div>
              ) : (
                <div className="space-y-3">
                  <textarea
                    value={helpMessage}
                    onChange={(e) => setHelpMessage(e.target.value)}
                    placeholder="Descreva exatamente o ponto em que você travou..."
                    rows={3}
                    className="w-full bg-[#111827] border border-[#1E293B] rounded-xl p-3 text-xs sm:text-sm text-white focus:outline-none focus:border-[#C5A059]"
                  />
                  <button
                    onClick={handleSendHelpTicket}
                    disabled={helpSending || !helpMessage.trim()}
                    className="w-full py-3 bg-[#C5A059] hover:bg-[#D6B570] disabled:opacity-50 text-black font-bold text-xs sm:text-sm rounded-xl transition-all flex items-center justify-center gap-2"
                  >
                    <Send className="w-4 h-4" />
                    <span>{helpSending ? "Enviando..." : "Enviar dúvida para nossa equipe"}</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* MODAL 2: NÃO SE APLICA AO MEU NEGÓCIO (Spec §6.2, AC-06)      */}
      {/* ============================================================== */}
      {showDismissModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl max-w-md w-full p-6 sm:p-8 shadow-2xl">
            <div className="flex items-center justify-between mb-4 pb-4 border-b border-[#1E293B]">
              <div className="flex items-center gap-2 text-red-400">
                <XCircle className="w-5 h-5" />
                <h3 className="font-bold text-white text-base">Não se aplica ao seu negócio?</h3>
              </div>
              <button onClick={() => setShowDismissModal(false)} className="text-[#9CA3AF] hover:text-white">
                ✕
              </button>
            </div>

            <p className="text-xs text-[#CBD5E1] mb-4 leading-relaxed">
              Ao dispensar esta missão, nossa Central recalculará as etapas dependentes e promoverá a próxima prioridade que faz sentido para você.
            </p>

            <div className="space-y-3 mb-6">
              <label className="text-xs font-bold text-white block">
                Conte o motivo da dispensa:
              </label>
              <textarea
                value={dismissReason}
                onChange={(e) => setDismissReason(e.target.value)}
                placeholder="Exemplo: Não utilizo WhatsApp comercial para fechamento / Meu modelo é 100% loja física..."
                rows={3}
                className="w-full bg-[#111827] border border-[#1E293B] rounded-xl p-3 text-xs sm:text-sm text-white focus:outline-none focus:border-red-400"
              />
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setShowDismissModal(false)}
                className="flex-1 py-3 bg-[#162032] hover:bg-[#1E293B] text-[#9CA3AF] font-semibold text-xs rounded-xl"
              >
                Voltar
              </button>
              <button
                onClick={handleDismissSubmit}
                disabled={dismissSubmitting || dismissReason.trim().length < 5}
                className="flex-1 py-3 bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white font-bold text-xs rounded-xl transition-all"
              >
                {dismissSubmitting ? "Recalculando..." : "Confirmar e Recalcular"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* MODAL 3: CONCLUIR MISSÃO COM EVIDÊNCIA & ATIVO (Spec §7, §12.1) */}
      {/* ============================================================== */}
      {showCompleteModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl max-w-lg w-full p-6 sm:p-8 shadow-2xl">
            <div className="flex items-center justify-between mb-4 pb-4 border-b border-[#1E293B]">
              <div className="flex items-center gap-2 text-emerald-400">
                <CheckCircle2 className="w-5 h-5" />
                <h3 className="font-bold text-white text-base">Registrar Evidência de Conclusão</h3>
              </div>
              <button onClick={() => setShowCompleteModal(false)} className="text-[#9CA3AF] hover:text-white">
                ✕
              </button>
            </div>

            <p className="text-xs text-[#CBD5E1] mb-6 leading-relaxed">
              O Orion se baseia em evidências reais aplicadas. Ao registrar o que foi feito, você cria um ativo durável para a marca <strong className="text-white">{data.greeting.marca}</strong>.
            </p>

            <div className="space-y-4 mb-6">
              <div>
                <label className="text-xs font-bold text-white block mb-1">
                  Texto final ou notas da entrega:
                </label>
                <textarea
                  value={completionEvidence}
                  onChange={(e) => setCompletionEvidence(e.target.value)}
                  placeholder="Cole aqui o texto final da sua proposta, frase de CTA, notas do teste ou resumo da execução..."
                  rows={4}
                  className="w-full bg-[#111827] border border-[#1E293B] rounded-xl p-3 text-xs sm:text-sm text-white focus:outline-none focus:border-emerald-400"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-white block mb-1">
                  Link público ou comprovante (opcional):
                </label>
                <input
                  type="url"
                  value={completionUrl}
                  onChange={(e) => setCompletionUrl(e.target.value)}
                  placeholder="https://instagram.com/seu_perfil ou link do post"
                  className="w-full bg-[#111827] border border-[#1E293B] rounded-xl p-3 text-xs text-white focus:outline-none focus:border-emerald-400"
                />
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setShowCompleteModal(false)}
                className="flex-1 py-3 bg-[#162032] hover:bg-[#1E293B] text-[#9CA3AF] font-semibold text-xs rounded-xl"
              >
                Voltar
              </button>
              <button
                onClick={handleCompleteSubmit}
                disabled={completeSubmitting}
                className="flex-1 py-3 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold text-xs sm:text-sm rounded-xl transition-all shadow-lg shadow-emerald-600/20"
              >
                {completeSubmitting ? "Salvando..." : "Salvar Entrega e Concluir"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* MODAL 4: ADIAR MISSÃO (SNOOZE)                                  */}
      {/* ============================================================== */}
      {showSnoozeModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl max-w-sm w-full p-6 shadow-2xl">
            <h3 className="font-bold text-white text-base mb-3 flex items-center gap-2">
              <Clock className="w-5 h-5 text-[#C5A059]" />
              Adiar esta Missão
            </h3>
            <p className="text-xs text-[#9CA3AF] mb-4">
              Por quantos dias você deseja adiar a execução desta prioridade?
            </p>

            <div className="grid grid-cols-3 gap-2 mb-6">
              {[1, 3, 7].map((days) => (
                <button
                  key={days}
                  onClick={() => setSnoozeDays(days)}
                  className={`py-2 rounded-xl text-xs font-bold border transition-colors ${
                    snoozeDays === days
                      ? "bg-[#C5A059] text-black border-[#C5A059]"
                      : "bg-[#162032] text-white border-[#1E293B]"
                  }`}
                >
                  {days} {days === 1 ? "dia" : "dias"}
                </button>
              ))}
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setShowSnoozeModal(false)}
                className="flex-1 py-2.5 bg-[#162032] text-[#9CA3AF] font-semibold text-xs rounded-xl"
              >
                Cancelar
              </button>
              <button
                onClick={async () => {
                  await handleAction("snooze", { days: snoozeDays });
                  setShowSnoozeModal(false);
                }}
                className="flex-1 py-2.5 bg-[#C5A059] text-black font-bold text-xs rounded-xl"
              >
                Confirmar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
