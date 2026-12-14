"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  Building,
  User,
  Mail,
  Phone,
  MapPin,
  Globe,
  Instagram,
  RefreshCw,
  CheckCircle2,
  Shield,
  Target,
  Award,
  Users,
  AlertTriangle,
  BookOpen,
  Sun,
  Moon,
  Save,
  Check,
  ExternalLink,
  ArrowRight,
  TrendingUp,
  FileCheck,
  Sliders,
  Compass,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useMarcoZeroTheme } from "@/components/dashboard/ThemeContext";
import { getSafeAvatarUrl } from "@/lib/avatar";
import { PrismaSuggestionsBanner } from "@/components/dashboard/marco-zero/PrismaSuggestionsBanner";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "@/components/dashboard/marco-zero/api";

type TabId =
  | "identificacao"
  | "instagram"
  | "posicionamento"
  | "oferta"
  | "publico"
  | "branding"
  | "tema";

interface BusinessProfileData {
  // Identificação & Contato
  brand_name: string;
  legal_name: string;
  document_id: string;
  founder_name: string;
  founder_role: string;
  email: string;
  whatsapp: string;
  city_state: string;
  website_url: string;
  instagram_handle: string;

  // Posicionamento & Mercado
  niche: string;
  subniche: string;
  macro_niche_slug?: string;
  subniche_slug?: string;
  custom_niche_label?: string;
  market_segment: string;
  business_model: string;
  years_in_market: string;
  monthly_revenue_tier: string;
  avg_ticket: string;

  // Oferta Central & Mecanismo Único
  flagship_offer_name: string;
  flagship_price: string;
  core_promise: string;
  hidden_problem: string;
  unique_mechanism: string;
  delivery_format: string;
  guarantee_type: string;
  deliverables: string;

  // Público-Alvo, ICP & Psicografia
  target_buyer_role: string;
  demographics: string;
  core_pain: string;
  core_desire: string;
  sales_objection: string;
  daily_symptoms: string;
  false_belief: string;

  // Branding, Tom de Voz & Diretrizes
  brand_archetype: string;
  tone_of_voice: string;
  forbidden_terms: string;
  editorial_pillars: string[];
  common_enemy: string;

  // Telemetria do Instagram
  instagram_real?: {
    handle?: string;
    clean_handle?: string;
    full_name?: string;
    biography?: string;
    profile_pic_url?: string;
    followers?: number;
    following?: number;
    posts_count?: number;
    engagement_rate?: number;
    audited_posts_count?: number;
    last_synced_at?: string;
    apify_configured?: boolean;
    source?: string;
  };
}

const INITIAL_PROFILE: BusinessProfileData = {
  brand_name: "Presença Autoral",
  legal_name: "",
  document_id: "",
  founder_name: "Estrategista",
  founder_role: "Fundador & Diretor Geral",
  email: "",
  whatsapp: "",
  city_state: "São Paulo, SP · Brasil",
  website_url: "",
  instagram_handle: "@sua.marca",

  niche: "Serviços Especializados & Consultoria",
  subniche: "Estratégia de Posicionamento e Autoridade",
  macro_niche_slug: "",
  subniche_slug: "",
  custom_niche_label: "",
  market_segment: "B2B",
  business_model: "Consultoria & Serviços Especializados",
  years_in_market: "3 a 5 anos",
  monthly_revenue_tier: "R$ 50.000 a R$ 100.000",
  avg_ticket: "R$ 5.000",

  flagship_offer_name: "Programa de Acompanhamento Estratégico",
  flagship_price: "R$ 5.000",
  core_promise:
    "Posicionar a sua marca com clareza, autoridade e atração previsível de clientes qualificados.",
  hidden_problem:
    "Execução dispersa e conteúdos sem conexão com o processo real de vendas da empresa.",
  unique_mechanism:
    "Método Marco Zero: Diagnóstico de posicionamento aliado a criação de conteúdo autoral e página de conversão.",
  delivery_format: "Híbrido (Encontros Estratégicos + Execução)",
  guarantee_type: "Garantia Condicional de Entrega e Acompanhamento de Resultados",
  deliverables:
    "Estudo do Negócio em 5 Volumes, Página de Links Sob Medida, Pautas Semanais do Estúdio e Métricas de Conversão.",

  target_buyer_role: "Empresários, Fundadores e Tomadores de Decisão",
  demographics: "30 a 55 anos, líderes com operação ativa e clientes regulares",
  core_pain:
    "Dependência excessiva de indicações boca-a-boca e perda de tempo com reuniões desqualificadas.",
  core_desire:
    "Ter uma presença clara onde o cliente já chega pronto para comprar, respeitando o preço e a experiência da marca.",
  sales_objection:
    "Será que este método se aplica exatamente ao meu segmento?",
  daily_symptoms:
    "Sensação de apagar incêndios diariamente e esforço de divulgação com retorno incerto.",
  false_belief:
    "Acreditar que precisa postar todo dia ou seguir tendências passageiras para crescer no digital.",

  brand_archetype: "Especialista e Consultivo",
  tone_of_voice: "Claro, Autoral, Direto e Confiável",
  forbidden_terms:
    "Promessas exageradas, 'arraste para cima', 'clique no link da bio', fórmulas mágicas, jargões genéricos de IA.",
  editorial_pillars: [
    "Visão de Mercado e Diagnóstico Prático",
    "Bastidores do Método e Processo de Trabalho",
    "Estudos de Caso e Provas Concretas",
  ],
  common_enemy:
    "A divulgação genérica de posts vazios sem estratégia comercial.",
};

export default function ConfiguracoesPage() {
  const { theme, setTheme } = useMarcoZeroTheme();
  const { activeTenantId } = useActiveClient();

  const [activeTab, setActiveTab] = useState<TabId>("identificacao");
  const [profile, setProfile] = useState<BusinessProfileData>(INITIAL_PROFILE);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [syncingApify, setSyncingApify] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [syncFeedback, setSyncFeedback] = useState<string | null>(null);
  const [avatarImgFailed, setAvatarImgFailed] = useState<boolean>(false);

  const profileStorageKey = activeTenantId
    ? `marco_zero_business_profile_v2_${activeTenantId}`
    : "marco_zero_business_profile_v2";
  const tenantQs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";

  const resolvedConfigAvatar = getSafeAvatarUrl(profile.instagram_real?.profile_pic_url);
  useEffect(() => {
    setAvatarImgFailed(false);
  }, [resolvedConfigAvatar]);
  const [taxonomyMacros, setTaxonomyMacros] = useState<
    Array<{
      slug: string;
      name: string;
      regulatory_body?: string;
      subniches: Array<{ slug: string; name: string }>;
    }>
  >([]);
  const [canonicalSubCount, setCanonicalSubCount] = useState<number>(148);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    fetch(`${API_URL}/api/prisma/taxonomy`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data && Array.isArray(data.macros)) {
          setTaxonomyMacros(data.macros);
          if (typeof data.canonical_subniche_count === "number") {
            setCanonicalSubCount(data.canonical_subniche_count);
          }
        }
      })
      .catch(() => {});
  }, [API_URL]);

  const getToken = () => {
    if (typeof window === "undefined") return null;
    return (
      localStorage.getItem("orion_token") ||
      sessionStorage.getItem("orion_token")
    );
  };

  // Carrega cadastro completo da API e cache isolado por workspace
  const loadProfile = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    setSaveError(null);
    setSavedSuccess(null);

    if (typeof window !== "undefined") {
      try {
        const localSaved = localStorage.getItem(profileStorageKey);
        if (localSaved) {
          const parsed = JSON.parse(localSaved);
          setProfile({ ...INITIAL_PROFILE, ...parsed });
        } else {
          setProfile(INITIAL_PROFILE);
        }
      } catch {
        setProfile(INITIAL_PROFILE);
      }
    }

    try {
      const token = getToken();
      if (token) {
        const data = await apiFetch<Partial<BusinessProfileData>>(
          `/api/business-memory/business-profile${tenantQs}`
        );
        setProfile((prev) => ({
          ...prev,
          ...data,
          editorial_pillars:
            Array.isArray(data.editorial_pillars) && data.editorial_pillars.length > 0
              ? data.editorial_pillars
              : prev.editorial_pillars,
          instagram_real: data.instagram_real || prev.instagram_real,
        }));

        if (typeof window !== "undefined") {
          localStorage.setItem(profileStorageKey, JSON.stringify(data));
          if (data.instagram_handle) {
            localStorage.setItem("marco_zero_instagram_handle", data.instagram_handle);
          }
        }
      }
    } catch (err: any) {
      setLoadError(
        err?.message || "Não foi possível carregar os dados do negócio no servidor."
      );
    } finally {
      setLoading(false);
    }
  }, [profileStorageKey, tenantQs]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  // Atualiza um campo do perfil
  const updateField = (field: keyof BusinessProfileData, value: any) => {
    setProfile((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  // Salva o cadastro completo no banco de dados (zero falso sucesso em erro HTTP)
  const handleSaveAll = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setSaving(true);
    setSavedSuccess(null);
    setSaveError(null);

    try {
      await apiFetch(`/api/business-memory/business-profile${tenantQs}`, {
        method: "PUT",
        body: JSON.stringify(profile),
      });

      if (typeof window !== "undefined") {
        localStorage.setItem(profileStorageKey, JSON.stringify(profile));
        localStorage.setItem(
          "marco_zero_instagram_handle",
          profile.instagram_handle
        );
        localStorage.setItem(
          "marco_zero_client_info",
          JSON.stringify({
            name: profile.founder_name,
            project: profile.brand_name,
          })
        );
        window.dispatchEvent(
          new CustomEvent("marco_zero_profile_updated", { detail: profile })
        );
      }

      setSavedSuccess("Cadastro do negócio e parâmetros salvos com sucesso no banco de dados.");
      setTimeout(() => setSavedSuccess(null), 4500);
    } catch (err: any) {
      setSaveError(
        err?.message ||
          "Erro ao salvar no servidor. Nenhuma alteração foi persistida no banco."
      );
    } finally {
      setSaving(false);
    }
  };

  // Executa sincronização em tempo real via Apify
  const handleSyncApify = async () => {
    const handleClean = profile.instagram_handle.replace(/^@/, "").trim();
    if (!handleClean) {
      setSaveError("Por favor, preencha o @ do Instagram antes de sincronizar.");
      return;
    }

    setSaveError(null);
    setSyncingApify(true);
    setSyncFeedback("Sincronizando dados públicos do seu perfil no Instagram...");

    try {
      const data = await apiFetch<any>(`/api/business-memory/sync-instagram${tenantQs}`, {
        method: "POST",
        timeoutMs: 45_000,
        body: JSON.stringify({
          handle: handleClean,
          run_apify_live: true,
        }),
      });

      if (data.metrics) {
        const updatedProfile = {
          ...profile,
          instagram_handle: data.handle || `@${handleClean}`,
          instagram_real: data.metrics,
        };
        setProfile(updatedProfile);

        if (typeof window !== "undefined") {
          localStorage.setItem(
            "marco_zero_instagram_handle",
            data.handle || `@${handleClean}`
          );
          localStorage.setItem(profileStorageKey, JSON.stringify(updatedProfile));
          window.dispatchEvent(
            new CustomEvent("marco_zero_profile_updated", { detail: updatedProfile })
          );
        }
      }

      setSyncFeedback(
        `✓ Sincronização concluída com sucesso! ${
          data.metrics?.followers
            ? `${data.metrics.followers.toLocaleString("pt-BR")} seguidores auditados.`
            : "Métricas atualizadas."
        }`
      );
      setTimeout(() => setSyncFeedback(null), 5000);
    } catch (err: any) {
      setSyncFeedback(`⚠️ Aviso: ${err.message || "Erro de conexão com o Apify."}`);
      setTimeout(() => setSyncFeedback(null), 5000);
    } finally {
      setSyncingApify(false);
    }
  };

  const tabs = [
    { id: "identificacao", label: "Identificação e Contato", icon: Building },
    { id: "instagram", label: "Instagram e Métricas", icon: Instagram },
    { id: "posicionamento", label: "Posicionamento e Mercado", icon: Target },
    { id: "oferta", label: "Oferta e Diferencial", icon: Award },
    { id: "publico", label: "Público e Clientes", icon: Users },
    { id: "branding", label: "Identidade e Tom de Voz", icon: BookOpen },
    { id: "tema", label: "Aparência da Tela", icon: Sun },
  ];

  return (
    <div className="space-y-8 animate-fade-in-up w-full pb-16">
      {/* =====================================================================
          1. CABEÇALHO COM BOTÃO DE SALVAR GLOBAL
          ===================================================================== */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-2 border-b border-[var(--mz-rule)]">
        <div>
          <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1">
            Dados do Negócio · Marco Zero
          </span>
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Dados do Negócio e Preferências
          </h1>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-2.5 max-w-2xl leading-relaxed">
            Configure as informações da sua empresa. Os dados cadastrados
            aqui orientam o Estúdio de Conteúdo, a Página de Links e os estudos do seu negócio.
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <button
            type="button"
            onClick={handleSaveAll}
            disabled={saving}
            className="mz-btn-primary inline-flex items-center gap-2.5 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.14em] cursor-pointer shadow-lg"
          >
            {saving ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                <span>Gravando no Banco...</span>
              </>
            ) : (
              <>
                <Save className="w-4 h-4 text-[var(--mz-action-accent)]" />
                <span>Salvar Cadastro do Negócio</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* FEEDBACK DE SUCESSO OU ERRO */}
      <AnimatePresence>
        {savedSuccess && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mz-stage p-4 text-xs font-semibold text-[var(--mz-text)] flex items-center gap-3 border-l-2 border-[var(--mz-gold)] shadow-md"
          >
            <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
            <span>{savedSuccess}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {(loadError || saveError) && (
        <div className="mz-stage p-4 text-xs font-semibold text-red-700 bg-red-50/90 border border-red-200 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{saveError || loadError}</span>
          </div>
          <div className="flex items-center gap-2">
            {loadError && (
              <button
                type="button"
                onClick={loadProfile}
                className="mz-btn-secondary px-3 py-1.5 text-xs font-bold cursor-pointer"
              >
                Tentar novamente
              </button>
            )}
            {saveError && (
              <button
                type="button"
                onClick={() => handleSaveAll()}
                className="mz-btn-secondary px-3 py-1.5 text-xs font-bold cursor-pointer"
              >
                Tentar novamente
              </button>
            )}
          </div>
        </div>
      )}

      {/* PAINEL O PRISMA DESCOBRIU (PROPOSTAS AUDITÁVEIS SEM SOBRESCRITA) */}
      <PrismaSuggestionsBanner onUpdated={loadProfile} />

      {/* =====================================================================
          2. NAVEGAÇÃO ENTRE ABAS ESTRATÉGICAS (ESTÉTICA MINIMALISTA & NOBRE)
          ===================================================================== */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-none border-b border-[var(--mz-rule-subtle)]">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id as TabId)}
              className={`inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold transition-all whitespace-nowrap cursor-pointer ${
                isActive
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle)]"
              }`}
            >
              <Icon
                className={`w-4 h-4 ${
                  isActive
                    ? "text-[var(--mz-action-accent)]"
                    : "text-[var(--mz-muted)]"
                }`}
              />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* =====================================================================
          3. CONTEÚDO DAS ABAS
          ===================================================================== */}

      {/* ABA 1: IDENTIFICAÇÃO & CONTATO */}
      {activeTab === "identificacao" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Etapa 01 · Identificação Corporativa
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Dados Institucionais & Contato
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-2xl leading-relaxed">
              Informações jurídicas, institucionais e canais oficiais que legitimam a sua
              operação comercial perante clientes de alto ticket.
            </p>
          </div>

          {/* Cartão de Identidade Visual Oficial (Foto do Perfil Importada via Apify) */}
          <div className="flex items-center gap-4 p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            {resolvedConfigAvatar && !avatarImgFailed ? (
              <img
                key={resolvedConfigAvatar}
                src={resolvedConfigAvatar}
                alt={profile.founder_name}
                referrerPolicy="no-referrer"
                onError={() => setAvatarImgFailed(true)}
                className="w-14 h-14 rounded-2xl object-cover border-2 border-[var(--mz-gold)] shadow-sm shrink-0"
              />
            ) : (
              <div className="w-14 h-14 rounded-2xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border border-[var(--mz-gold)]/40 flex items-center justify-center font-abhaya text-2xl font-bold shrink-0">
                {profile.founder_name?.charAt(0)?.toUpperCase() || "E"}
              </div>
            )}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                Foto de Perfil Oficial
              </span>
              <p className="text-xs font-semibold text-[var(--mz-text)]">
                {profile.instagram_real?.profile_pic_url
                  ? "Foto sincronizada em alta definição via Apify (utilizada em todo o Marco Zero)"
                  : "A foto de perfil será importada e atualizada automaticamente ao sincronizar o Instagram via Apify"}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-4 gap-6">
            {/* Nome da Marca */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Building className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Nome da Marca / Projeto *
              </label>
              <input
                type="text"
                value={profile.brand_name}
                onChange={(e) => updateField("brand_name", e.target.value)}
                placeholder="Ex: VRTICE · Arquitetura Digital"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Razão Social */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <FileCheck className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Razão Social Oficial
              </label>
              <input
                type="text"
                value={profile.legal_name}
                onChange={(e) => updateField("legal_name", e.target.value)}
                placeholder="Ex: Vrtice Inteligencia e Tecnologia Ltda"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* CNPJ / CPF */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Shield className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> CNPJ ou CPF
              </label>
              <input
                type="text"
                value={profile.document_id}
                onChange={(e) => updateField("document_id", e.target.value)}
                placeholder="00.000.000/0001-00"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Nome do Fundador */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <User className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Fundador / Estrategista *
              </label>
              <input
                type="text"
                value={profile.founder_name}
                onChange={(e) => updateField("founder_name", e.target.value)}
                placeholder="Seu nome completo"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Cargo / Função */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Award className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Cargo / Função Oficial
              </label>
              <input
                type="text"
                value={profile.founder_role}
                onChange={(e) => updateField("founder_role", e.target.value)}
                placeholder="Ex: Fundador & Diretor Geral"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* E-mail Corporativo */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Mail className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> E-mail Corporativo *
              </label>
              <input
                type="email"
                value={profile.email}
                onChange={(e) => updateField("email", e.target.value)}
                placeholder="contato@suamarca.com.br"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* WhatsApp Comercial */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Phone className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> WhatsApp Comercial com DDD *
              </label>
              <input
                type="text"
                value={profile.whatsapp}
                onChange={(e) => updateField("whatsapp", e.target.value)}
                placeholder="5511999999999"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
              <span className="text-[10px] text-[var(--mz-muted)] block">
                Usado para direcionamento de leads na sua Link Page.
              </span>
            </div>

            {/* Localização */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <MapPin className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Cidade, UF e País
              </label>
              <input
                type="text"
                value={profile.city_state}
                onChange={(e) => updateField("city_state", e.target.value)}
                placeholder="São Paulo, SP · Brasil"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Website Oficial */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] flex items-center gap-1.5">
                <Globe className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Website Oficial
              </label>
              <input
                type="url"
                value={profile.website_url}
                onChange={(e) => updateField("website_url", e.target.value)}
                placeholder="https://suamarca.com.br"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
          </div>
        </section>
      )}

      {/* ABA 2: INSTAGRAM & SINCRONIZAÇÃO APIFY EM TEMPO REAL */}
      {activeTab === "instagram" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-6 pb-6 border-b border-[var(--mz-rule)]">
            <div className="flex items-start gap-4">
              <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-[#F58529] via-[#DD2A7B] to-[#8134AF] flex items-center justify-center text-white shrink-0 shadow-md">
                <Instagram className="w-7 h-7 stroke-[2]" />
              </div>
              <div>
                <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1">
                  Conexão com Instagram
                </span>
                <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                  Conta do Instagram e Métricas Reais
                </h2>
                <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-xl leading-relaxed">
                  Defina o @ oficial do seu negócio e sincronize os dados públicos para acompanhar seguidores, engajamento e histórico de publicações.
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={handleSyncApify}
              disabled={syncingApify}
              className="mz-btn-primary inline-flex items-center gap-2 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.14em] shrink-0 cursor-pointer shadow-md"
            >
              <RefreshCw
                className={`w-4 h-4 text-[var(--mz-action-accent)] ${
                  syncingApify ? "animate-spin" : ""
                }`}
              />
              <span>
                {syncingApify ? "Sincronizando..." : "Sincronizar Instagram Agora"}
              </span>
            </button>
          </div>

          {syncFeedback && (
            <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] text-xs font-semibold text-[var(--mz-text)] flex items-center gap-2">
              <Compass className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
              <span>{syncFeedback}</span>
            </div>
          )}

          {/* Input do @ do Instagram */}
          <div className="max-w-md space-y-2">
            <label className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
              @ do Perfil Oficial da Marca *
            </label>
            <div className="relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-sm font-bold text-[var(--mz-gold-text)]">
                @
              </span>
              <input
                type="text"
                value={profile.instagram_handle.replace(/^@/, "")}
                onChange={(e) =>
                  updateField(
                    "instagram_handle",
                    `@${e.target.value.replace(/^@/, "").trim()}`
                  )
                }
                placeholder="sua.marca"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] pl-9 pr-4 py-3 text-sm font-semibold text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
            <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
              Digite apenas o identificador da conta (ex: natgeo ou clinica.estetica).
            </p>
          </div>

          {/* Painel de Telemetria Auditada Real */}
          <div className="pt-4 border-t border-[var(--mz-rule)] space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] flex items-center gap-2">
                <TrendingUp className="w-4 h-4" /> Métricas Atuais do Perfil
              </h3>
              {profile.instagram_real?.last_synced_at && (
                <span className="text-[11px] text-[var(--mz-muted)]">
                  Última sincronização:{" "}
                  {new Date(profile.instagram_real.last_synced_at).toLocaleString("pt-BR")}
                </span>
              )}
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                  Seguidores Reais
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums">
                  {profile.instagram_real?.followers
                    ? profile.instagram_real.followers.toLocaleString("pt-BR")
                    : "0"}
                </p>
                <span className="text-[10px] text-[var(--mz-gold-text)] font-semibold block">
                  Base Oficial Auditada
                </span>
              </div>

              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                  Taxa Média de Engajamento
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums">
                  {profile.instagram_real?.engagement_rate
                    ? `${profile.instagram_real.engagement_rate}%`
                    : "0.0%"}
                </p>
                <span className="text-[10px] text-[var(--mz-muted)] block">
                  Interações / Seguidores
                </span>
              </div>

              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                  Publicações Totais
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums">
                  {profile.instagram_real?.posts_count ?? "0"}
                </p>
                <span className="text-[10px] text-[var(--mz-muted)] block">
                  Posts no Perfil
                </span>
              </div>

              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                  Contas Seguidas
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums">
                  {profile.instagram_real?.following ?? "0"}
                </p>
                <span className="text-[10px] text-[var(--mz-muted)] block">
                  Following
                </span>
              </div>
            </div>

            {/* Biografia Real e Dados do Perfil */}
            {profile.instagram_real?.biography && (
              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                  Biografia Auditada na Meta
                </span>
                <p className="text-xs text-[var(--mz-text)] leading-relaxed whitespace-pre-wrap font-medium">
                  {profile.instagram_real.biography}
                </p>
              </div>
            )}
          </div>
        </section>
      )}

      {/* ABA 3: POSICIONAMENTO & MERCADO */}
      {activeTab === "posicionamento" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Etapa 02 · Estrutura de Mercado
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Posicionamento & Modelo de Negócio
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-2xl leading-relaxed">
              Mapeie o nicho de mercado, a modalidade de entrega e os parâmetros financeiros
              que sustentam a escala da sua empresa.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-4 gap-6">
            {/* Macro-Nicho Pré-Estudado (S4) */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                Macro-Nicho Setorial (Pré-Estudo Marco Zero) *
              </label>
              {taxonomyMacros.length > 0 ? (
                <select
                  value={profile.macro_niche_slug || ""}
                  onChange={(e) => {
                    const mSlug = e.target.value;
                    const mObj = taxonomyMacros.find((m) => m.slug === mSlug);
                    const firstSub = mObj?.subniches?.[0];
                    setProfile((prev) => ({
                      ...prev,
                      macro_niche_slug: mSlug,
                      subniche_slug: firstSub?.slug || "",
                      niche: mSlug && mSlug !== "outro" && mObj ? mObj.name : prev.niche,
                      subniche:
                        firstSub && firstSub.slug !== "outro" ? firstSub.name : prev.subniche,
                    }));
                  }}
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
                >
                  <option value="">Selecione um dos 16 Macro-Nichos...</option>
                  {taxonomyMacros.map((m) => (
                    <option key={m.slug} value={m.slug}>
                      {m.name}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  type="text"
                  value={profile.niche}
                  onChange={(e) => updateField("niche", e.target.value)}
                  placeholder="Ex: Medicina Integrativa, Direito Tributário"
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
                />
              )}
            </div>

            {/* Subnicho Micro de Especialidade (S4) */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                Subnicho Micro ({canonicalSubCount} Pré-Estudados + Outro)
              </label>
              {taxonomyMacros.length > 0 && profile.macro_niche_slug ? (
                <select
                  value={profile.subniche_slug || ""}
                  onChange={(e) => {
                    const sSlug = e.target.value;
                    const mObj = taxonomyMacros.find((m) => m.slug === profile.macro_niche_slug);
                    const sObj = mObj?.subniches.find((s) => s.slug === sSlug);
                    setProfile((prev) => ({
                      ...prev,
                      subniche_slug: sSlug,
                      subniche: sSlug !== "outro" && sObj ? sObj.name : prev.subniche,
                    }));
                  }}
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
                >
                  <option value="">Selecione o Subnicho...</option>
                  {(
                    taxonomyMacros.find((m) => m.slug === profile.macro_niche_slug)?.subniches || []
                  ).map((s) => (
                    <option key={s.slug} value={s.slug}>
                      {s.name}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  type="text"
                  value={profile.subniche}
                  onChange={(e) => updateField("subniche", e.target.value)}
                  placeholder="Ex: Longevidade & Performance Hormonal"
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
                />
              )}
            </div>

            {/* Campo condicional quando o cliente escolhe "Outro" */}
            {(profile.macro_niche_slug === "outro" || profile.subniche_slug === "outro") && (
              <div className="space-y-1.5 sm:col-span-2">
                <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                  Especifique seu Nicho & Subnicho (Aprendizado Automático Marco Zero) *
                </label>
                <input
                  type="text"
                  value={profile.custom_niche_label || ""}
                  onChange={(e) => {
                    const v = e.target.value;
                    setProfile((prev) => ({
                      ...prev,
                      custom_niche_label: v,
                      subniche: v || prev.subniche,
                      niche: prev.macro_niche_slug === "outro" ? v || prev.niche : prev.niche,
                    }));
                  }}
                  placeholder="Ex: Clínica de Tricologia Integrativa e Transplante Capilar Feminino"
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/60 px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
                />
                <span className="text-[11px] text-[var(--mz-muted)] block">
                  O Marco Zero criará e armazenará um Pré-Estudo exclusivo para este subnicho na memória setorial.
                </span>
              </div>
            )}

            {/* Segmento de Mercado */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Segmento de Mercado *
              </label>
              <select
                value={profile.market_segment}
                onChange={(e) => updateField("market_segment", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="B2B">B2B (Empresas & Tomadores de Decisão)</option>
                <option value="B2C">B2C (Consumidor Final)</option>
                <option value="Híbrido B2B/B2C">Híbrido (B2B & B2C)</option>
                <option value="D2C">D2C (Direct to Consumer)</option>
              </select>
            </div>

            {/* Modelo de Negócio */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Modelo de Negócio *
              </label>
              <select
                value={profile.business_model}
                onChange={(e) => updateField("business_model", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="Consultoria & Serviços Especializados">
                  Consultoria & Serviços Especializados
                </option>
                <option value="Infoproduto / Educação Premium">
                  Educação Premium & Mentorias
                </option>
                <option value="Clínica / Escritório Físico">
                  Clínica / Escritório / Atendimento Físico
                </option>
                <option value="SaaS / Software / Tecnologia">
                  Software / Tecnologia / SaaS
                </option>
                <option value="Assessoria & Gestão Contínua">
                  Assessoria & Gestão Contínua (Retainer)
                </option>
              </select>
            </div>

            {/* Tempo de Mercado */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Tempo de Mercado / Fundação
              </label>
              <select
                value={profile.years_in_market}
                onChange={(e) => updateField("years_in_market", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="Menos de 1 ano">Menos de 1 ano (Fundação Recente)</option>
                <option value="1 a 3 anos">1 a 3 anos (Em Tração)</option>
                <option value="3 a 5 anos">3 a 5 anos (Consolidado)</option>
                <option value="Mais de 5 anos">Mais de 5 anos (Maduro)</option>
                <option value="Mais de 10 anos">Mais de 10 anos (Tradição Sólida)</option>
              </select>
            </div>

            {/* Faturamento Médio Mensal */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Faixa de Faturamento Mensal
              </label>
              <select
                value={profile.monthly_revenue_tier}
                onChange={(e) => updateField("monthly_revenue_tier", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="Até R$ 20.000">Até R$ 20.000 / mês</option>
                <option value="R$ 20.000 a R$ 50.000">R$ 20.000 a R$ 50.000 / mês</option>
                <option value="R$ 50.000 a R$ 100.000">R$ 50.000 a R$ 100.000 / mês</option>
                <option value="R$ 100.000 a R$ 300.000">R$ 100.000 a R$ 300.000 / mês</option>
                <option value="R$ 300.000 a R$ 1.000.000">R$ 300.000 a R$ 1.000.000 / mês</option>
                <option value="Acima de R$ 1.000.000">Acima de R$ 1.000.000 / mês</option>
              </select>
            </div>

            {/* Ticket Médio */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Ticket Médio Atual (R$) *
              </label>
              <input
                type="text"
                value={profile.avg_ticket}
                onChange={(e) => updateField("avg_ticket", e.target.value)}
                placeholder="Ex: R$ 5.000"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
          </div>
        </section>
      )}

      {/* ABA 4: OFERTA CENTRAL & MECANISMO ÚNICO */}
      {activeTab === "oferta" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Etapa 03 · O Mecanismo Central
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Oferta Carro-Chefe & Diferencial Incomparável
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-2xl leading-relaxed">
              O núcleo de valor que diferencia a sua solução de qualquer alternativa genérica.
              Esta seção abastece diretamente o motor de copywriting autoral do Estúdio.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            {/* Nome da Oferta */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Nome da Oferta Carro-Chefe *
              </label>
              <input
                type="text"
                value={profile.flagship_offer_name}
                onChange={(e) => updateField("flagship_offer_name", e.target.value)}
                placeholder="Ex: Programa de Acompanhamento Estratégico 360"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Preço de Venda */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Valor / Preço de Venda do Carro-Chefe *
              </label>
              <input
                type="text"
                value={profile.flagship_price}
                onChange={(e) => updateField("flagship_price", e.target.value)}
                placeholder="Ex: R$ 5.000 ou R$ 12.000 / ano"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Promessa Central */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Promessa Central / Transformação Desejada *
              </label>
              <textarea
                rows={3}
                value={profile.core_promise}
                onChange={(e) => updateField("core_promise", e.target.value)}
                placeholder="Ex: Posicionar a sua marca pela clareza diagnóstica, eliminando a dependência de indicações aleatórias."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Problema Oculto Resolvido */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Problema Oculto Resolvido (A dor real que o mercado não vê)
              </label>
              <textarea
                rows={2}
                value={profile.hidden_problem}
                onChange={(e) => updateField("hidden_problem", e.target.value)}
                placeholder="Ex: O cliente não sofre por falta de posts, e sim pela ausência de um posicionamento diagnóstico que gere respeito imediato."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Mecanismo Único */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Mecanismo Único / Diferencial Incomparável *
              </label>
              <textarea
                rows={3}
                value={profile.unique_mechanism}
                onChange={(e) => updateField("unique_mechanism", e.target.value)}
                placeholder="Ex: Método proprietário de 3 etapas com esteira diagnóstica, estudo canônico em 5 volumes e sua página manufaturada sob medida."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Formato de Entrega */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Formato de Entrega
              </label>
              <input
                type="text"
                value={profile.delivery_format}
                onChange={(e) => updateField("delivery_format", e.target.value)}
                placeholder="Ex: Presencial, Online, Consultoria One-on-One"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Garantia */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Garantia Oferecida
              </label>
              <input
                type="text"
                value={profile.guarantee_type}
                onChange={(e) => updateField("guarantee_type", e.target.value)}
                placeholder="Ex: Garantia Condicional de Execução de 60 dias"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Entregáveis Concretos */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Entregáveis Concretos da Oferta (O que o cliente realmente recebe ao comprar)
              </label>
              <input
                type="text"
                value={profile.deliverables}
                onChange={(e) => updateField("deliverables", e.target.value)}
                placeholder="Ex: Diagnóstico Inicial, 4 Encontros de Estratégia, Página Publicada e Suporte Direto"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
          </div>
        </section>
      )}

      {/* ABA 5: PÚBLICO-ALVO, ICP & PSICOGRAFIA */}
      {activeTab === "publico" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Etapa 04 · Perfil do Comprador
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Público-Alvo e Comportamento de Compra
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-2xl leading-relaxed">
              Descreva os principais problemas, objetivos e dúvidas frequentes de quem contrata o seu negócio.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 2xl:grid-cols-3 gap-6">
            {/* Tomador de Decisão */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Perfil ou Cargo do Cliente Ideal *
              </label>
              <input
                type="text"
                value={profile.target_buyer_role}
                onChange={(e) => updateField("target_buyer_role", e.target.value)}
                placeholder="Ex: Fundadores, Sócios de Escritórios, Médicos Cirurgiões"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Demografia */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Faixa Etária e Características
              </label>
              <input
                type="text"
                value={profile.demographics}
                onChange={(e) => updateField("demographics", e.target.value)}
                placeholder="Ex: 35 a 55 anos, líderes com empresa ativa"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>

            {/* Maior Problema */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Principal Problema ou Preocupação do Cliente *
              </label>
              <textarea
                rows={3}
                value={profile.core_pain}
                onChange={(e) => updateField("core_pain", e.target.value)}
                placeholder="Ex: Depender apenas de indicações e perder contratos para concorrentes menos qualificados."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Maior Desejo */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Principal Resultado Desejado pelo Cliente *
              </label>
              <textarea
                rows={3}
                value={profile.core_desire}
                onChange={(e) => updateField("core_desire", e.target.value)}
                placeholder="Ex: Ser reconhecido no segmento e receber contatos qualificados toda semana."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Principal Objeção de Vendas */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Principal Objeção de Vendas enfrentada no Comercial
              </label>
              <textarea
                rows={2}
                value={profile.sales_objection}
                onChange={(e) => updateField("sales_objection", e.target.value)}
                placeholder="Ex: 'Será que terei tempo para aplicar o método na minha rotina corrida?'"
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Falsa Crença */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Falsa Crença do Mercado (O mito que você combate)
              </label>
              <textarea
                rows={2}
                value={profile.false_belief}
                onChange={(e) => updateField("false_belief", e.target.value)}
                placeholder="Ex: Achar que presença digital exige dancinhas diárias e exposição invasiva da vida íntima."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
            </div>

            {/* Sintomas Diários */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Sintomas e Frustrações Diárias do Comprador
              </label>
              <input
                type="text"
                value={profile.daily_symptoms}
                onChange={(e) => updateField("daily_symptoms", e.target.value)}
                placeholder="Ex: Reuniões improdutivas, propostas sem resposta, retrabalho e equipe desalinhada."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
          </div>
        </section>
      )}

      {/* ABA 6: BRANDING, TOM DE VOZ & DIRETRIZES */}
      {activeTab === "branding" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Etapa 05 · Identidade & Semiótica
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Branding, Tom de Voz & Diretrizes Editoriais
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-2xl leading-relaxed">
              Defina a linguagem canônica e os limites inegociáveis de comunicação da sua marca
              para garantir sofisticação e consistência absoluta.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            {/* Arquétipo Dominante */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Arquétipo Dominante da Marca *
              </label>
              <select
                value={profile.brand_archetype}
                onChange={(e) => updateField("brand_archetype", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="O Soberano / O Sábio">O Soberano / O Sábio (Liderança, Rigor & Excelência)</option>
                <option value="O Criador / O Visionário">O Criador / O Visionário (Inovação & Autoridade Estética)</option>
                <option value="O Herói / O Conquistador">O Herói (Superação de Gargalos & Resultados Tangíveis)</option>
                <option value="O Mago / O Transformador">O Mago (Transformação Estratégica Profunda)</option>
                <option value="O Fora da Lei / O Rebelde">O Fora da Lei (Ruptura com o Senso Comum do Mercado)</option>
              </select>
            </div>

            {/* Tom de Voz */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Tom de Voz Oficial *
              </label>
              <select
                value={profile.tone_of_voice}
                onChange={(e) => updateField("tone_of_voice", e.target.value)}
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors cursor-pointer"
              >
                <option value="Soberano, Autoral, Preciso e Incisivo">
                  Soberano, Autoral, Preciso e Incisivo
                </option>
                <option value="Técnico, Analítico e Fundamentado">
                  Técnico, Analítico e Fundamentado em Dados
                </option>
                <option value="Provocativo, Direto e Sem Filtros">
                  Provocativo, Direto e Sem Eufemismos
                </option>
                <option value="Nobre, Acolhedor e Empático de Alta Performance">
                  Nobre, Empático e Elevado
                </option>
              </select>
            </div>

            {/* Termos Proibidos (Blacklist) */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Termos Proibidos / Blacklist de Vocabulário (O que NUNCA usar)
              </label>
              <textarea
                rows={2}
                value={profile.forbidden_terms}
                onChange={(e) => updateField("forbidden_terms", e.target.value)}
                placeholder="Ex: Gatilhos baratos, 'arraste para cima', 'clique no link da bio', promessas milagrosas, 'fórmula secreta', jargões de IA..."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors leading-relaxed"
              />
              <span className="text-[10px] text-[var(--mz-muted)] block">
                O motor do Estúdio de Conteúdo jamais utilizará essas palavras ao redigir seus roteiros.
              </span>
            </div>

            {/* Inimigo Comum do Mercado */}
            <div className="sm:col-span-2 space-y-1.5">
              <label className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                Inimigo Comum do Mercado (O que a sua marca combate publicamente)
              </label>
              <input
                type="text"
                value={profile.common_enemy}
                onChange={(e) => updateField("common_enemy", e.target.value)}
                placeholder="Ex: O marketing amador sem estratégia, a mediocridade de conteúdos genéricos de IA."
                className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-3 text-sm text-[var(--mz-text)] font-semibold focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
              />
            </div>
          </div>
        </section>
      )}

      {/* ABA 7: ESTÉTICA DA INTERFACE & TEMAS */}
      {activeTab === "tema" && (
        <section className="mz-stage p-7 sm:p-9 space-y-8 animate-fade-in">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
              Personalização Visual
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Tema da Plataforma
            </h2>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1 max-w-xl leading-relaxed">
              Alterne instantaneamente entre a estética clara soberana tradicional
              e a atmosfera noturna clássica.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 pt-2">
            {/* Card Tema Soberano */}
            <button
              type="button"
              onClick={() => setTheme("sovereign")}
              className={`p-6 rounded-2xl text-left transition-all border-2 cursor-pointer relative overflow-hidden ${
                theme === "sovereign"
                  ? "bg-[#FAF8F4] border-[var(--mz-gold)] shadow-lg"
                  : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50"
              }`}
            >
              {theme === "sovereign" && (
                <span className="absolute top-4 right-4 px-2.5 py-0.5 rounded-full bg-[#2B1C12] text-[#C7A96F] text-[10px] font-bold uppercase tracking-wider">
                  Ativo
                </span>
              )}
              <div className="w-10 h-10 rounded-xl bg-[#2B1C12] text-[#C7A96F] flex items-center justify-center mb-4 shadow-sm">
                <Sun className="w-5 h-5" />
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[#2B1C12]">
                Tema Claro
              </h3>
              <p className="text-xs text-[#6E5D4F] mt-1.5 leading-relaxed">
                Fundo claro em tom marfim, leitura confortável e destaques em dourado e marrom.
              </p>
            </button>

            {/* Card Tema Escuro */}
            <button
              type="button"
              onClick={() => setTheme("legacy")}
              className={`p-6 rounded-2xl text-left transition-all border-2 cursor-pointer relative overflow-hidden ${
                theme === "legacy"
                  ? "bg-[#0E1420] border-[#D4AF37] shadow-lg"
                  : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] hover:border-[#D4AF37]/50"
              }`}
            >
              {theme === "legacy" && (
                <span className="absolute top-4 right-4 px-2.5 py-0.5 rounded-full bg-[#D4AF37] text-[#07090E] text-[10px] font-bold uppercase tracking-wider">
                  Ativo
                </span>
              )}
              <div className="w-10 h-10 rounded-xl bg-[#141C2B] text-[#D4AF37] flex items-center justify-center mb-4 shadow-sm">
                <Moon className="w-5 h-5" />
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[#F5F2EB]">
                Tema Escuro
              </h3>
              <p className="text-xs text-[#948E80] mt-1.5 leading-relaxed">
                Fundo escuro com contraste suave, ideal para ambientes com pouca luz.
              </p>
            </button>
          </div>
        </section>
      )}

      {/* =====================================================================
          4. BOTÃO FIXO / INFERIOR PARA SALVAR AS ALTERAÇÕES
          ===================================================================== */}
      <div className="pt-6 border-t border-[var(--mz-rule)] flex flex-col sm:flex-row items-center justify-between gap-4">
        <p className="text-xs text-[var(--mz-muted)]">
          Todos os dados cadastrados são sincronizados com o banco relacional e alimentam
          a geração de conteúdo autoral.
        </p>

        <button
          type="button"
          onClick={handleSaveAll}
          disabled={saving}
          className="mz-btn-primary inline-flex items-center gap-2.5 px-8 py-3.5 text-xs font-bold uppercase tracking-[0.14em] cursor-pointer shadow-xl w-full sm:w-auto justify-center"
        >
          {saving ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
              <span>Gravando no Banco...</span>
            </>
          ) : (
            <>
              <Check className="w-4 h-4 text-[var(--mz-action-accent)] stroke-[2.5]" />
              <span>Salvar Cadastro do Negócio</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
