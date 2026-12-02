"use client";

import React, { useEffect, useState, useMemo } from "react";
import Link from "next/link";
import { CohortFrente3Panel } from "./CohortFrente3Panel";
import {
  Briefcase,
  Calendar,
  Clock,
  Video,
  User,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Minimize2,
  FileText,
  Printer,
  Download,
  CheckCircle2,
  AlertCircle,
  BookOpen,
  Compass,
  ArrowRight,
  RefreshCw,
  Eye,
  X,
  ShieldCheck,
  TrendingUp,
  Award,
  Users,
  Edit3,
  Save,
} from "lucide-react";

interface AdminClientItem {
  tenant_id: number;
  name: string;
  niche: string;
  social_handle: string;
  owner_name: string;
  owner_email: string;
  tier: string;
  billing_status: string;
  is_consulting: boolean;
  meeting_status: string;
  scheduled_at: string;
  meet_url: string;
  strategist_name: string;
}

interface MeetingData {
  status: string;
  status_label: string;
  scheduled_at: string;
  scheduled_date_formatted: string;
  meet_url: string;
  strategist_name: string;
  strategist_role: string;
  duration_minutes: number;
  agenda: string[];
  reschedule_url: string;
  notes?: string;
}

interface SlideData {
  id: string;
  number: number;
  eixo_id: string;
  eixo_label: string;
  title: string;
  subtitle: string;
  bullets: string[];
  takeaway: string;
  strategist_notes: string;
}

interface EixoSummary {
  id: string;
  number: number;
  title: string;
  subtitle: string;
  summary: string;
  available: boolean;
}

export function ConsultoriaHub() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Dados da API
  const [isConsultingClient, setIsConsultingClient] = useState(true);
  const [isStaff, setIsStaff] = useState(false);
  const [productType, setProductType] = useState<"consulting" | "subscription">("consulting");
  const [activeTenant, setActiveTenant] = useState<{
    id: number;
    name: string;
    niche?: string;
    owner_name?: string;
    owner_email?: string;
  } | null>(null);
  const [meeting, setMeeting] = useState<MeetingData | null>(null);
  const [eixos, setEixos] = useState<EixoSummary[]>([]);
  const [slides, setSlides] = useState<SlideData[]>([]);

  // Console do Estrategista (Staff)
  const [adminClients, setAdminClients] = useState<AdminClientItem[]>([]);
  const [selectedTenantId, setSelectedTenantId] = useState<number | null>(null);
  const [grantingConsulting, setGrantingConsulting] = useState(false);

  // Modal de Agendamento / Edição de Reunião
  const [showMeetingModal, setShowMeetingModal] = useState(false);
  const [savingMeeting, setSavingMeeting] = useState(false);
  const [meetingForm, setMeetingForm] = useState({
    scheduled_at: "",
    meet_url: "",
    strategist_name: "",
    status: "agendada",
    notes: "",
  });

  // Estados de navegação
  const [activeTab, setActiveTab] = useState<"slides" | "dossiers" | "cohort">("slides");
  const [currentSlideIndex, setCurrentSlideIndex] = useState(0);
  const [showNotes, setShowNotes] = useState(true);
  const [isFullscreen, setIsFullscreen] = useState(false);

  // Modal de visualização de PDF de eixo
  const [selectedEixoModal, setSelectedEixoModal] = useState<any | null>(null);
  const [loadingEixo, setLoadingEixo] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getAuthHeaders = (): Record<string, string> => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;
    return headers;
  };

  const loadAdminClients = async () => {
    try {
      const res = await fetch(`${API_URL}/api/consultoria/admin/clients`, {
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setAdminClients(data.clients || []);
      }
    } catch {
      // Silencioso para clientes não-staff
    }
  };

  const loadConsultoriaData = async (tenantIdOverride?: number | null) => {
    try {
      setLoading(true);
      setError(null);
      const headers = getAuthHeaders();
      const targetId = tenantIdOverride !== undefined ? tenantIdOverride : selectedTenantId;
      const querySuffix = targetId ? `?tenant_id=${targetId}` : "";

      // 1. Overview
      const resOverview = await fetch(`${API_URL}/api/consultoria/overview${querySuffix}`, { headers });
      if (!resOverview.ok) throw new Error("Não foi possível carregar os dados da consultoria.");
      const dataOverview = await resOverview.json();

      setIsConsultingClient(Boolean(dataOverview.is_consulting_client));
      setIsStaff(Boolean(dataOverview.is_staff));
      setProductType(dataOverview.product_type || "consulting");
      setActiveTenant(dataOverview.tenant || null);
      setMeeting(dataOverview.meeting || null);
      setEixos(dataOverview.eixos || []);
      setCurrentSlideIndex(0);

      if (dataOverview.meeting) {
        setMeetingForm({
          scheduled_at: dataOverview.meeting.scheduled_at || "",
          meet_url: dataOverview.meeting.meet_url || "",
          strategist_name: dataOverview.meeting.strategist_name || "",
          status: dataOverview.meeting.status || "agendada",
          notes: dataOverview.meeting.notes || "",
        });
      }

      if (dataOverview.is_staff) {
        loadAdminClients();
      }

      // 2. Slides da apresentação (quando elegível)
      if (dataOverview.is_consulting_client || dataOverview.is_staff) {
        const resSlides = await fetch(`${API_URL}/api/consultoria/presentation${querySuffix}`, { headers });
        if (resSlides.ok) {
          const dataSlides = await resSlides.json();
          setSlides(dataSlides.slides || []);
        } else {
          setSlides([]);
        }
      } else {
        setSlides([]);
      }
    } catch (err: any) {
      setError(err.message || "Erro de conexão.");
    } finally {
      setLoading(false);
    }
  };

  // Carrega visão geral e slides da consultoria
  useEffect(() => {
    loadConsultoriaData(selectedTenantId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [API_URL, selectedTenantId]);

  // Controle de teclado para navegação de slides (← e →)
  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      if (activeTab !== "slides" || slides.length === 0) return;
      if (e.key === "ArrowRight" || e.key === "Space") {
        e.preventDefault();
        setCurrentSlideIndex((prev) => (prev < slides.length - 1 ? prev + 1 : prev));
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        setCurrentSlideIndex((prev) => (prev > 0 ? prev - 1 : prev));
      }
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [activeTab, slides.length]);

  // Abre estudo completo do eixo
  const openEixoDossier = async (eixoId: string) => {
    try {
      setLoadingEixo(true);
      const querySuffix = selectedTenantId ? `?tenant_id=${selectedTenantId}` : "";
      const res = await fetch(`${API_URL}/api/consultoria/eixo/${eixoId}${querySuffix}`, {
        headers: getAuthHeaders(),
      });
      if (!res.ok) throw new Error("Erro ao buscar detalhes do estudo.");
      const data = await res.json();
      setSelectedEixoModal(data);
    } catch (err: any) {
      alert("Não foi possível abrir o dossiê: " + err.message);
    } finally {
      setLoadingEixo(false);
    }
  };

  // Salva dados da reunião (Agendamento / Reagendamento)
  const handleSaveMeeting = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setSavingMeeting(true);
      const res = await fetch(`${API_URL}/api/consultoria/meeting`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          tenant_id: selectedTenantId || activeTenant?.id || undefined,
          scheduled_at: meetingForm.scheduled_at.trim() || undefined,
          meet_url: meetingForm.meet_url.trim() || undefined,
          strategist_name: meetingForm.strategist_name.trim() || undefined,
          status: meetingForm.status,
          notes: meetingForm.notes.trim() || undefined,
        }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Não foi possível salvar a reunião.");
      }
      const data = await res.json();
      setMeeting(data.meeting);
      setShowMeetingModal(false);
      if (isStaff) loadAdminClients();
    } catch (err: any) {
      alert("Erro ao agendar reunião: " + err.message);
    } finally {
      setSavingMeeting(false);
    }
  };

  // Libera Consultoria Anual para o cliente selecionado (uso Staff)
  const handleGrantConsulting = async (tenantId: number) => {
    try {
      setGrantingConsulting(true);
      const res = await fetch(`${API_URL}/api/consultoria/admin/clients/${tenantId}/grant-consulting`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          tier: "consultoria_anual",
          duration_days: 370,
          notes: "Consultoria Anual ativada via Console do Estrategista.",
        }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Erro ao ativar consultoria.");
      }
      await loadAdminClients();
      await loadConsultoriaData(tenantId);
    } catch (err: any) {
      alert(err.message || "Falha ao ativar consultoria.");
    } finally {
      setGrantingConsulting(false);
    }
  };

  const currentSlide = slides[currentSlideIndex] || null;

  return (
    <div className="space-y-7 pb-24 font-montserrat text-[#261810]">
      {/* ===================================================================
          1. TOPO: IDENTIDADE E BANNER DE REUNIÃO DE CONSULTORIA
          =================================================================== */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 border-b border-[#3E2B1E]/10 pb-5">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#C7A96F]/16 border border-[#C7A96F]/35 text-[#8A6832] font-mono text-[11px] font-bold uppercase tracking-wider mb-2">
            <Briefcase className="w-3.5 h-3.5 text-[#8A6832]" />
            Consultoria Estratégica Marco Zero · Pacote Anual
          </div>
          <h1 className="font-abhaya text-3xl sm:text-4xl font-bold tracking-tight text-[#090909]">
            Apresentação e Estudos do Negócio
          </h1>
          <p className="text-xs sm:text-sm text-[#6E5D4F] mt-1 max-w-2xl leading-relaxed">
            Acesso aos 4 estudos preparados para o seu negócio: Público,
            Marca, Linha Editorial 60/40 e Textos de Vendas para acompanhar na reunião.
          </p>
        </div>

        {/* Status do Pacote */}
        <div className="flex items-center gap-3">
          {isConsultingClient ? (
            <div className="p-3 px-4 rounded-2xl bg-[#FFFFFF] border border-[#C7A96F]/40 shadow-sm flex items-center gap-3">
              <Award className="w-6 h-6 text-[#8A6832]" />
              <div>
                <div className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-semibold">
                  Pacote Ativo
                </div>
                <div className="text-xs font-bold text-[#261810]">
                  Consultoria Anual + 4 Dossiês
                </div>
              </div>
            </div>
          ) : (
            <div className="p-3 px-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 flex items-center gap-3">
              <AlertCircle className="w-5 h-5 text-amber-600 shrink-0" />
              <div>
                <div className="font-mono text-[10px] uppercase font-semibold text-amber-700">
                  Assinatura de Software
                </div>
                <div className="text-xs font-bold">Sem Consultoria Ativa</div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* ===================================================================
          1.5. CONSOLE DO ESTRATEGISTA (EXCLUSIVO STAFF/ADMIN)
          =================================================================== */}
      {isStaff && adminClients.length > 0 && (
        <div className="p-4 sm:p-5 rounded-3xl bg-[#FAF8F4] border border-[#C7A96F]/45 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start sm:items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-[#261810] text-[#C7A96F] flex items-center justify-center shrink-0">
              <Users className="w-5 h-5" />
            </div>
            <div>
              <div className="font-mono text-[10px] uppercase tracking-[0.14em] text-[#8A6832] font-bold">
                MODO ESTRATEGISTA · OPERAÇÃO DA CARTEIRA
              </div>
              <div className="text-xs text-[#6E5D4F] mt-0.5">
                {adminClients.filter((c) => c.is_consulting).length} cliente(s) em Consultoria ·{" "}
                {adminClients.filter((c) => c.meeting_status === "agendada").length} reunião(ões) agendada(s)
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <select
              value={selectedTenantId ?? activeTenant?.id ?? ""}
              onChange={(e) => setSelectedTenantId(e.target.value ? Number(e.target.value) : null)}
              className="px-3.5 py-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/20 text-xs font-semibold text-[#261810] focus:outline-none focus:border-[#8A6832] max-w-xs"
            >
              {adminClients.map((c) => (
                <option key={c.tenant_id} value={c.tenant_id}>
                  {c.name} ({c.is_consulting ? "Consultoria" : c.tier}) · {c.niche}
                </option>
              ))}
            </select>

            {(() => {
              const currentClient = adminClients.find(
                (c) => c.tenant_id === (selectedTenantId ?? activeTenant?.id)
              );
              if (currentClient && !currentClient.is_consulting) {
                return (
                  <button
                    type="button"
                    disabled={grantingConsulting}
                    onClick={() => handleGrantConsulting(currentClient.tenant_id)}
                    className="px-4 py-2.5 rounded-full bg-[#8A6832] hover:bg-[#6E5D4F] disabled:opacity-60 text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <Award className="w-3.5 h-3.5" />
                    {grantingConsulting ? "Ativando..." : "Ativar Consultoria Anual"}
                  </button>
                );
              }
              return null;
            })()}
          </div>
        </div>
      )}

      {/* Alerta caso seja assinante comum (incentivo ao upgrade para Consultoria Anual) */}
      {!isConsultingClient && (
        <div className="p-5 sm:p-6 rounded-3xl bg-[#261810] text-[#FAF8F4] flex flex-col md:flex-row md:items-center justify-between gap-5 border border-[#C7A96F]/40 shadow-lg">
          <div className="space-y-1.5 max-w-2xl">
            <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-semibold">
              FOCO PRINCIPAL MARCO ZERO · UPGRADE PARA CONSULTORIA
            </div>
            <h3 className="font-abhaya text-xl sm:text-2xl font-bold">
              Você possui o plano de Assinatura do Software.
            </h3>
            <p className="text-xs sm:text-sm text-[#FAF8F4]/80 leading-relaxed">
              Nosso pacote principal é a <strong>Consultoria Anual</strong>: nele você recebe a reunião
              individual com estrategista, a apresentação completa e os 4 PDFs estruturados
              (Persona, Branding, Linha Editorial 60/40 e Copywriting completo com Carta de Vendas).
            </p>
          </div>
          <Link
            href="/#planos"
            className="shrink-0 px-6 py-3.5 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all shadow-md"
          >
            Fazer Upgrade para Consultoria Anual
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      )}

      {/* ===================================================================
          2. CARD EXECUTIVO: SUA REUNIÃO DE CONSULTORIA AGENDADA
          =================================================================== */}
      {meeting && (
        <div className="p-6 sm:p-7 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 shadow-[0_20px_50px_-20px_rgba(38,24,16,0.08)] space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#3E2B1E]/10 pb-4">
            <div className="flex items-center gap-3">
              <span className="w-3 h-3 rounded-full bg-emerald-500 animate-pulse" />
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-semibold">
                  ENCONTRO ESTRATÉGICO INDIVIDUAL
                </span>
                <h2 className="text-base sm:text-lg font-bold text-[#261810]">
                  {meeting.status_label}
                </h2>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {meeting.meet_url && (
                <a
                  href={meeting.meet_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-5 py-2.5 rounded-full bg-[#8A6832] hover:bg-[#6E5D4F] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-2 transition-all shadow-sm"
                >
                  <Video className="w-4 h-4" />
                  Entrar no Google Meet
                  <ExternalLink className="w-3.5 h-3.5 opacity-80" />
                </a>
              )}
              {(isConsultingClient || isStaff) && (
                <button
                  type="button"
                  onClick={() => setShowMeetingModal(true)}
                  className="px-4 py-2.5 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] text-xs font-semibold border border-[#3E2B1E]/15 inline-flex items-center gap-1.5 transition-all cursor-pointer"
                >
                  <Edit3 className="w-3.5 h-3.5 text-[#8A6832]" />
                  {meeting.status === "agendada" ? "Editar / Remarcar" : "Marcar Dia da Reunião"}
                </button>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/10 space-y-1">
              <div className="font-mono text-[10px] text-[#6E5D4F] uppercase font-semibold flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5 text-[#8A6832]" /> Data &amp; Horário
              </div>
              <div className="font-bold text-[#261810] text-sm leading-snug">
                {meeting.scheduled_date_formatted}
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/10 space-y-1">
              <div className="font-mono text-[10px] text-[#6E5D4F] uppercase font-semibold flex items-center gap-1.5">
                <User className="w-3.5 h-3.5 text-[#8A6832]" /> Estrategista Responsável
              </div>
              <div className="font-bold text-[#261810] text-sm">
                {meeting.strategist_name}
              </div>
              <div className="text-[11px] text-[#6E5D4F]">{meeting.strategist_role}</div>
            </div>

            <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/10 space-y-1">
              <div className="font-mono text-[10px] text-[#6E5D4F] uppercase font-semibold flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5 text-[#8A6832]" /> Formato &amp; Duração
              </div>
              <div className="font-bold text-[#261810] text-sm">
                60 minutos ao vivo
              </div>
              <div className="text-[11px] text-[#6E5D4F]">
                Alinhamento dos 4 estudos + plano tático
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ===================================================================
          3. SELETOR DE MODO: APRESENTAÇÃO EM SLIDES VS DOSSIÊS EM PDF
          =================================================================== */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#3E2B1E]/10 pb-2">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setActiveTab("slides")}
            className={`px-5 py-2.5 rounded-full text-xs font-bold transition-all cursor-pointer inline-flex items-center gap-2 ${
              activeTab === "slides"
                ? "bg-[#261810] text-[#FAF8F4] shadow-sm"
                : "bg-[#FFFFFF] text-[#6E5D4F] hover:text-[#261810] border border-[#3E2B1E]/12"
            }`}
          >
            <Briefcase className="w-3.5 h-3.5" />
            Apresentação em Slides (Modo Reunião)
            <span className="font-mono text-[10px] opacity-75">
              ({slides.length} slides)
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("dossiers")}
            className={`px-5 py-2.5 rounded-full text-xs font-bold transition-all cursor-pointer inline-flex items-center gap-2 ${
              activeTab === "dossiers"
                ? "bg-[#261810] text-[#FAF8F4] shadow-sm"
                : "bg-[#FFFFFF] text-[#6E5D4F] hover:text-[#261810] border border-[#3E2B1E]/12"
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            Central dos 4 Dossiês em PDF
            <span className="font-mono text-[10px] opacity-75">
              (Persona · Branding · Linha · Copy)
            </span>
          </button>

          {isStaff && (
            <button
              type="button"
              onClick={() => setActiveTab("cohort")}
              className={`px-5 py-2.5 rounded-full text-xs font-bold transition-all cursor-pointer inline-flex items-center gap-2 ${
                activeTab === "cohort"
                  ? "bg-[#8A6832] text-[#FAF8F4] shadow-sm"
                  : "bg-[#FAF8F4] text-[#8A6832] hover:bg-[#F3EFE6] border border-[#C7A96F]/45"
              }`}
            >
              <Users className="w-3.5 h-3.5" />
              Coorte Piloto · Frente 3
            </button>
          )}
        </div>

        {activeTab === "slides" && (
          <div className="flex items-center gap-2 text-xs text-[#6E5D4F]">
            <button
              type="button"
              onClick={() => setShowNotes(!showNotes)}
              className="px-3 py-1.5 rounded-lg bg-[#FFFFFF] border border-[#3E2B1E]/12 font-medium hover:text-[#261810] transition-colors"
            >
              {showNotes ? "Ocultar Notas do Consultor" : "Mostrar Notas do Consultor"}
            </button>
          </div>
        )}
      </div>

      {/* ===================================================================
          4. ABA 1: PLAYER DE APRESENTAÇÃO EM SLIDES (COM ÍNDICE LATERAL EM 1080P/2160P)
          =================================================================== */}
      {activeTab === "slides" && currentSlide && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-stretch">
          {/* Índice lateral de slides em 1080p/2160p */}
          <aside className="hidden xl:flex xl:col-span-4 2xl:col-span-3 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 p-5 flex-col justify-between max-h-[600px]">
            <div className="pb-3 border-b border-[#3E2B1E]/10 flex items-center justify-between">
              <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
                Roteiro da Apresentação
              </span>
              <span className="font-mono text-[10px] text-[#6E5D4F]">
                {slides.length} slides
              </span>
            </div>
            <div className="space-y-1.5 overflow-y-auto custom-scrollbar py-2 flex-1 pr-1">
              {slides.map((sl, sIdx) => {
                const isActive = sIdx === currentSlideIndex;
                return (
                  <button
                    key={sl.id}
                    type="button"
                    onClick={() => setCurrentSlideIndex(sIdx)}
                    className={`w-full text-left px-3 py-2.5 rounded-xl border transition-all flex items-start gap-2.5 cursor-pointer ${
                      isActive
                        ? "bg-[#261810] text-[#FAF8F4] border-[#8A6832]"
                        : "bg-[#FAF8F4] text-[#261810] border-[#3E2B1E]/10 hover:border-[#8A6832]/50"
                    }`}
                  >
                    <span className="font-mono text-[10px] font-bold text-[#8A6832] shrink-0 mt-0.5">
                      {String(sl.number).padStart(2, "0")}
                    </span>
                    <div className="min-w-0">
                      <p className="text-xs font-bold truncate">{sl.title}</p>
                      <span className="text-[10px] opacity-75 truncate block">
                        {sl.eixo_label}
                      </span>
                    </div>
                  </button>
                );
              })}
            </div>
          </aside>

          <div className="xl:col-span-8 2xl:col-span-9 relative rounded-3xl bg-[#FFFFFF] border border-[#C7A96F]/45 shadow-[0_24px_60px_-20px_rgba(38,24,16,0.12)] p-7 sm:p-12 overflow-hidden flex flex-col justify-between min-h-[520px]">
            {/* Cabeçalho do Slide */}
            <div className="border-b border-[#3E2B1E]/10 pb-5">
              <div className="flex items-center justify-between gap-3 mb-2">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-semibold">
                  {currentSlide.eixo_label}
                </span>
                <span className="font-mono text-xs text-[#6E5D4F] px-2.5 py-1 rounded-full bg-[#FAF8F4] border border-[#3E2B1E]/10">
                  Slide {currentSlide.number} de {slides.length}
                </span>
              </div>
              <h2 className="font-abhaya text-2xl sm:text-4xl font-bold text-[#090909] leading-tight">
                {currentSlide.title}
              </h2>
              <p className="text-xs sm:text-sm text-[#6E5D4F] mt-1 font-medium">
                {currentSlide.subtitle}
              </p>
            </div>

            {/* Conteúdo Central do Slide */}
            <div className="py-6 sm:py-8 space-y-4">
              <ul className="space-y-3.5">
                {currentSlide.bullets.map((bullet, idx) => (
                  <li key={idx} className="flex items-start gap-3 text-sm text-[#261810]">
                    <CheckCircle2 className="w-4 h-4 text-[#8A6832] shrink-0 mt-0.5" />
                    <span className="leading-relaxed">{bullet}</span>
                  </li>
                ))}
              </ul>

              {/* Ponto Principal */}
              {currentSlide.takeaway && (
                <div className="mt-6 p-4 rounded-2xl bg-[#FAF8F4] border-l-4 border-[#8A6832] border-t border-r border-b border-[#3E2B1E]/10 text-xs text-[#261810] leading-relaxed">
                  <span className="font-bold text-[#8A6832] uppercase tracking-wider font-mono block mb-0.5 text-[10px]">
                    Ponto Principal:
                  </span>
                  {currentSlide.takeaway}
                </div>
              )}
            </div>

            {/* Notas do Estrategista (opcional) */}
            {showNotes && currentSlide.strategist_notes && (
              <div className="p-3.5 rounded-xl bg-[#261810]/5 border border-[#261810]/10 text-xs text-[#6E5D4F] font-mono">
                <span className="font-bold text-[#261810]">Pauta do Estrategista: </span>
                {currentSlide.strategist_notes}
              </div>
            )}

            {/* Barra Inferior com Controles e Progresso */}
            <div className="pt-6 border-t border-[#3E2B1E]/10 flex flex-col sm:flex-row sm:items-center justify-between gap-4 mt-4">
              {/* Barra de Progresso */}
              <div className="w-full sm:w-1/2">
                <div className="h-1.5 w-full bg-[#FAF8F4] rounded-full overflow-hidden border border-[#3E2B1E]/10">
                  <div
                    className="h-full bg-[#8A6832] transition-all duration-300"
                    style={{
                      width: `${((currentSlideIndex + 1) / slides.length) * 100}%`,
                    }}
                  />
                </div>
                <div className="flex justify-between text-[10px] font-mono text-[#6E5D4F] mt-1">
                  <span>Início</span>
                  <span>
                    {Math.round(((currentSlideIndex + 1) / slides.length) * 100)}% concluído
                  </span>
                  <span>Próximos Passos</span>
                </div>
              </div>

              {/* Botões de Navegação */}
              <div className="flex items-center gap-2 self-end sm:self-auto">
                <button
                  type="button"
                  onClick={() =>
                    setCurrentSlideIndex((prev) => (prev > 0 ? prev - 1 : prev))
                  }
                  disabled={currentSlideIndex === 0}
                  className="px-4 py-2 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] disabled:opacity-40 text-xs font-semibold text-[#261810] border border-[#3E2B1E]/12 inline-flex items-center gap-1 cursor-pointer"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Anterior
                </button>
                <button
                  type="button"
                  onClick={() =>
                    setCurrentSlideIndex((prev) =>
                      prev < slides.length - 1 ? prev + 1 : prev
                    )
                  }
                  disabled={currentSlideIndex === slides.length - 1}
                  className="px-5 py-2 rounded-full bg-[#261810] hover:bg-[#3E2B1E] disabled:opacity-40 text-xs font-bold text-[#FAF8F4] inline-flex items-center gap-1 cursor-pointer"
                >
                  Próximo
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ===================================================================
          5. ABA 2: CENTRAL DOS 4 ESTUDOS EM PDF
          =================================================================== */}
      {activeTab === "dossiers" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
            {eixos.map((eixo) => (
              <div
                key={eixo.id}
                className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 p-6 sm:p-7 flex flex-col justify-between space-y-4 hover:border-[#8A6832]/50 transition-all shadow-[0_16px_40px_-20px_rgba(38,24,16,0.06)]"
              >
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-[#C7A96F]/18 text-[#8A6832]">
                      ESTUDO {eixo.number}
                    </span>
                    <span className="text-[11px] font-mono text-[#6E5D4F] flex items-center gap-1">
                      <FileText className="w-3.5 h-3.5 text-[#8A6832]" />
                      Pronto para PDF
                    </span>
                  </div>
                  <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[#090909]">
                    {eixo.title}
                  </h3>
                  <p className="text-xs text-[#6E5D4F] leading-relaxed">
                    {eixo.summary}
                  </p>
                </div>

                <div className="pt-3 border-t border-[#3E2B1E]/10 flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => openEixoDossier(eixo.id)}
                    className="flex-1 py-2.5 px-4 rounded-full bg-[#261810] hover:bg-[#3E2B1E] text-xs font-bold text-[#FAF8F4] inline-flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <Eye className="w-3.5 h-3.5" />
                    Abrir Estudo
                  </button>
                  <button
                    type="button"
                    onClick={() => openEixoDossier(eixo.id)}
                    className="py-2.5 px-4 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-xs font-semibold text-[#261810] border border-[#3E2B1E]/12 inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <Printer className="w-3.5 h-3.5 text-[#8A6832]" />
                    PDF
                  </button>
                </div>
              </div>
            ))}
          </div>

          <div className="p-5 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/10 flex items-start gap-3.5 text-xs text-[#6E5D4F]">
            <ShieldCheck className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
            <div>
              <span className="font-bold text-[#261810]">
                Impressão e Download em PDF:
              </span>{" "}
              Estes 4 estudos reúnem o planejamento preparado para o seu
              negócio. Ao clicar em <strong>PDF</strong>, a janela de impressão
              já é formatada automaticamente em folha A4 limpa, pronta para salvar ou imprimir.
            </div>
          </div>
        </div>
      )}

      {/* ===================================================================
          5.5. ABA 3 (EXCLUSIVA ESTRATEGISTA): COORTE PILOTO · FRENTE 3
          =================================================================== */}
      {isStaff && activeTab === "cohort" && (
        <CohortFrente3Panel
          apiUrl={API_URL}
          getAuthHeaders={getAuthHeaders}
          onSelectClientSlides={(tid) => {
            setSelectedTenantId(tid);
            setActiveTab("slides");
          }}
          onClientCreated={() => {
            loadAdminClients();
          }}
        />
      )}

      {/* ===================================================================
          6. MODAL DE VISUALIZAÇÃO E IMPRESSÃO DO DOSSIÊ (PDF READY)
          =================================================================== */}
      {selectedEixoModal && (
        <div className="fixed inset-0 z-50 bg-[#090909]/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-6 overflow-y-auto">
          <div className="bg-[#FFFFFF] border border-[#3E2B1E]/15 rounded-3xl w-full max-w-4xl max-h-[90vh] overflow-y-auto shadow-2xl p-6 sm:p-10 relative space-y-6">
            {/* Botão Fechar */}
            <button
              type="button"
              onClick={() => setSelectedEixoModal(null)}
              className="absolute top-5 right-5 p-2 rounded-full hover:bg-[#F3EFE6] text-[#6E5D4F] transition-colors"
            >
              <X className="w-5 h-5" />
            </button>

            {/* Cabeçalho Oficial do Dossiê */}
            <div className="border-b border-[#3E2B1E]/15 pb-5">
              <div className="flex items-center justify-between text-[11px] font-mono text-[#8A6832] uppercase tracking-wider mb-2">
                <span>MARCO ZERO · DOSSIÊ ESTRATÉGICO OFICIAL</span>
                <span>CONFIDENCIAL · USO EXCLUSIVO</span>
              </div>
              <h2 className="font-abhaya text-3xl sm:text-4xl font-bold text-[#090909]">
                {selectedEixoModal.eixo.title}
              </h2>
              <div className="flex flex-wrap items-center gap-3 text-xs text-[#6E5D4F] mt-2 font-mono">
                <span>Cliente: <strong>{selectedEixoModal.brand_name}</strong></span>
                <span>• Nicho: {selectedEixoModal.niche}</span>
                <span>• Emissão: {new Date(selectedEixoModal.generated_at).toLocaleDateString("pt-BR")}</span>
              </div>
            </div>

            {/* Conteúdo das Seções do Eixo */}
            <div className="space-y-6 text-sm text-[#261810]">
              {selectedEixoModal.eixo.sections?.map((sec: any, idx: number) => (
                <div key={idx} className="p-5 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/10 space-y-3">
                  <h4 className="font-bold text-base text-[#090909] font-abhaya text-lg">
                    {sec.title}
                  </h4>
                  {sec.content && (
                    <p className="text-xs sm:text-sm text-[#3E2B1E] leading-relaxed whitespace-pre-line">
                      {sec.content}
                    </p>
                  )}
                  {sec.bullets && (
                    <ul className="space-y-2 text-xs sm:text-sm">
                      {sec.bullets.map((b: string, bIdx: number) => (
                        <li key={bIdx} className="flex items-start gap-2">
                          <span className="text-[#8A6832] font-bold">•</span>
                          <span>{b}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                  {sec.comparison && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                      <div className="p-3.5 rounded-xl bg-red-50/70 border border-red-200 text-xs">
                        <div className="font-bold text-red-900 mb-1 uppercase font-mono text-[10px]">
                          O Velho Jeito (Status Quo)
                        </div>
                        <p className="text-red-800 leading-relaxed">{sec.comparison.old_way}</p>
                      </div>
                      <div className="p-3.5 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs">
                        <div className="font-bold text-emerald-900 mb-1 uppercase font-mono text-[10px]">
                          O Novo Jeito Marco Zero
                        </div>
                        <p className="text-emerald-800 leading-relaxed">{sec.comparison.new_way}</p>
                      </div>
                    </div>
                  )}
                  {sec.pillars && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                      {sec.pillars.map((p: any, pIdx: number) => (
                        <div key={pIdx} className="p-3.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1">
                          <div className="font-bold text-xs text-[#8A6832]">{p.name}</div>
                          <p className="text-xs text-[#3E2B1E]">{p.objective}</p>
                          <div className="text-[10px] text-[#6E5D4F] font-mono mt-1">
                            Formatos: {p.formats}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  {sec.arguments && (
                    <div className="space-y-2 pt-1">
                      {sec.arguments.map((arg: any, aIdx: number) => (
                        <div key={aIdx} className="p-3 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10 text-xs space-y-0.5">
                          <div className="font-bold text-[#261810]">{arg.thesis}</div>
                          <div className="text-[#6E5D4F]">{arg.proof}</div>
                        </div>
                      ))}
                    </div>
                  )}
                  {sec.hooks && (
                    <div className="space-y-1.5 pt-1">
                      {sec.hooks.map((h: string, hIdx: number) => (
                        <div key={hIdx} className="p-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10 text-xs italic">
                          “{h}”
                        </div>
                      ))}
                    </div>
                  )}
                  {sec.sales_letter_steps && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs pt-1">
                      {sec.sales_letter_steps.map((st: string, sIdx: number) => (
                        <div key={sIdx} className="p-2.5 rounded-xl bg-[#FFFFFF] border border-[#3E2B1E]/10">
                          {st}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Rodapé de Ações do Modal */}
            <div className="pt-4 border-t border-[#3E2B1E]/15 flex items-center justify-between gap-3">
              <span className="text-[11px] text-[#6E5D4F] font-mono">
                Marco Zero Growth OS · Consultoria Estratégica
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => window.print()}
                  className="px-5 py-2.5 rounded-full bg-[#8A6832] hover:bg-[#6E5D4F] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer shadow-sm"
                >
                  <Printer className="w-4 h-4" />
                  Imprimir / Salvar em PDF
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedEixoModal(null)}
                  className="px-4 py-2.5 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] text-xs font-semibold border border-[#3E2B1E]/15"
                >
                  Fechar
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ===================================================================
          MODAL: AGENDAR / EDITAR REUNIÃO DE CONSULTORIA
          =================================================================== */}
      {showMeetingModal && (
        <div className="fixed inset-0 z-50 bg-[#090909]/65 backdrop-blur-sm flex items-center justify-center p-4">
          <form
            onSubmit={handleSaveMeeting}
            className="bg-[#FFFFFF] w-full max-w-lg rounded-3xl border border-[#3E2B1E]/15 p-6 sm:p-7 shadow-2xl space-y-5"
          >
            <div className="flex items-start justify-between gap-3 border-b border-[#3E2B1E]/10 pb-4">
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-bold">
                  AGENDA DE CONSULTORIA · {activeTenant?.name || "WORKSPACE"}
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[#090909] mt-0.5">
                  Marcar / Atualizar Reunião
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setShowMeetingModal(false)}
                className="p-2 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-4 text-xs">
              <div>
                <label className="block font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold mb-1.5">
                  Data e Horário da Reunião
                </label>
                <input
                  type="text"
                  value={meetingForm.scheduled_at}
                  onChange={(e) => setMeetingForm((prev) => ({ ...prev, scheduled_at: e.target.value }))}
                  placeholder="Ex.: 27/11/2026 às 15:00 (Horário de Brasília)"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                />
              </div>

              <div>
                <label className="block font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold mb-1.5">
                  Link da Sala (Google Meet / Zoom)
                </label>
                <input
                  type="url"
                  value={meetingForm.meet_url}
                  onChange={(e) => setMeetingForm((prev) => ({ ...prev, meet_url: e.target.value }))}
                  placeholder="https://meet.google.com/xxx-yyyy-zzz"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold mb-1.5">
                    Estrategista Responsável
                  </label>
                  <input
                    type="text"
                    value={meetingForm.strategist_name}
                    onChange={(e) =>
                      setMeetingForm((prev) => ({ ...prev, strategist_name: e.target.value }))
                    }
                    placeholder="Ex.: Igor César · Estrategista Chefe"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold mb-1.5">
                    Status da Sessão
                  </label>
                  <select
                    value={meetingForm.status}
                    onChange={(e) => setMeetingForm((prev) => ({ ...prev, status: e.target.value }))}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                  >
                    <option value="agendada">Agendada (Confirmada)</option>
                    <option value="em_preparacao">Em Preparação dos Dossiês</option>
                    <option value="aguardando_agendamento">Aguardando Agendamento</option>
                    <option value="concluida">Concluída</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold mb-1.5">
                  Notas de Preparação / Pauta
                </label>
                <textarea
                  rows={3}
                  value={meetingForm.notes}
                  onChange={(e) => setMeetingForm((prev) => ({ ...prev, notes: e.target.value }))}
                  placeholder="Observações específicas para a reunião (ex.: foco em reposicionamento da oferta high-ticket e revisão da carta de vendas)."
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-[#261810] focus:outline-none focus:border-[#8A6832]"
                />
              </div>
            </div>

            <div className="pt-3 border-t border-[#3E2B1E]/10 flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowMeetingModal(false)}
                className="px-4 py-2.5 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] text-[#261810] text-xs font-semibold border border-[#3E2B1E]/15 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={savingMeeting}
                className="px-5 py-2.5 rounded-full bg-[#8A6832] hover:bg-[#6E5D4F] disabled:opacity-60 text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer shadow-sm"
              >
                <Save className="w-3.5 h-3.5" />
                {savingMeeting ? "Salvando..." : "Salvar Agendamento"}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
