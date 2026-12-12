"use client";

import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { motion, AnimatePresence } from "framer-motion";
import {
  X,
  CheckCircle2,
  ArrowRight,
  ArrowLeft,
  AlertTriangle,
  Play,
  Save,
  Check,
  Building2,
  Compass,
  RotateCw,
} from "lucide-react";
import { ApiError, apiFetch } from "./api";
import { useBilling } from "@/components/dashboard/BillingGate";
import { useActiveClient } from "@/contexts/ActiveClientContext";

interface StudyFormModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (msg: string) => void;
  onStudyStarted?: (studyId: number) => void;
}

interface SchemaField {
  key: string;
  label: string;
  kind: "text" | "textarea" | "select" | "checkbox";
  required: boolean;
  hint: string;
  placeholder: string;
  rows: number;
  options: Array<{ value: string; label: string }>;
  depends_on_type_prompt?: boolean;
}

interface SchemaStep {
  step: number;
  title: string;
  intro: string;
  fields: SchemaField[];
}

interface BusinessTypeOption {
  value: string;
  label: string;
  type_specific_prompt: string;
  type_specific_placeholder: string;
}

interface IntegrityWarning {
  field?: string;
  severity?: string;
  message?: string;
  suggestion?: string;
}

interface PrismaSchema {
  method: string;
  version: string;
  steps: SchemaStep[];
  business_types: BusinessTypeOption[];
  depth_levels: Array<{ value: string; label: string; description: string }>;
}

export function StudyFormModal({

  isOpen,
  onClose,
  onSuccess,
  onStudyStarted,
}: StudyFormModalProps) {
  const [mounted, setMounted] = useState(false);
  const [step, setStep] = useState<number>(1);
  const [saving, setSaving] = useState<boolean>(false);
  const { activeTenantId } = useActiveClient();
  const billing = useBilling();
  const canAccessPersonaStudy = billing?.canAccessPersonaStudy ?? true;
  const isTrial = billing?.isTrial ?? false;
  const [launching, setLaunching] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [loadingSchema, setLoadingSchema] = useState<boolean>(true);
  const [savedAt, setSavedAt] = useState<string | null>(null);
  const [percent, setPercent] = useState<number>(0);
  const [warnings, setWarnings] = useState<Array<IntegrityWarning | string>>([]);
  const [missingRequired, setMissingRequired] = useState<string[]>([]);

  const [schema, setSchema] = useState<PrismaSchema | null>(null);
  const [formData, setFormData] = useState<Record<string, string>>({});
  const [taxonomyMacros, setTaxonomyMacros] = useState<
    Array<{
      slug: string;
      name: string;
      regulatory_body?: string;
      subniches: Array<{ slug: string; name: string }>;
    }>
  >([]);

  const hydrated = useRef(false);
  const pending = useRef<Record<string, string>>({});
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const stepRef = useRef(1);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Bloqueio de scroll do body quando modal está aberto
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [isOpen]);

  // Fechar com Escape
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        flush();
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen]);

  // Autosave flush
  const flush = async () => {
    if (timer.current) clearTimeout(timer.current);
    timer.current = null;
    const fieldsToSave = pending.current;
    pending.current = {};
    if (!Object.keys(fieldsToSave).length && !stepRef.current) return;
    try {
      const res = await apiFetch<{ saved_at: string; progress: { percent: number } }>(
        "/api/business-memory/study-draft",
        {
          method: "PUT",
          body: JSON.stringify({
            fields: fieldsToSave,
            step: stepRef.current,
            tenant_id: activeTenantId ?? undefined,
          }),
        }
      );
      setSavedAt(res.saved_at);
      setPercent(res.progress.percent);
      checkIntegrity();
    } catch {
      pending.current = { ...fieldsToSave, ...pending.current };
    }
  };

  const goToStep = (n: number) => {
    stepRef.current = n;
    setStep(n);
    flush();
  };

  const updateField = (key: string, value: string) => {
    setFormData((prev) => ({ ...prev, [key]: value }));
    pending.current[key] = value;
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(flush, 700);
  };

  const checkIntegrity = async () => {
    try {
      const qs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
      const res = await apiFetch<{ warnings: Array<IntegrityWarning | string>; missing_required: string[] }>(
        `/api/prisma/briefing/integrity${qs}`
      );
      setWarnings(res.warnings || []);
      setMissingRequired(res.missing_required || []);
    } catch {
      // silencioso
    }
  };

  // Carrega o esquema do PRISMA e o rascunho salvo
  useEffect(() => {
    if (!isOpen) {
      hydrated.current = false;
      return;
    }
    if (hydrated.current) return;
    hydrated.current = true;
    setErrorMsg(null);
    setLoadingSchema(true);

    const qs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    Promise.all([
      apiFetch<PrismaSchema>("/api/prisma/schema"),
      apiFetch<{
        values: Record<string, string>;
        progress: { percent: number };
        resume_step: number;
        last_step: number | null;
        saved_at: string | null;
      }>(`/api/business-memory/study-draft${qs}`),
      apiFetch<{ warnings: Array<IntegrityWarning | string>; missing_required: string[] }>(`/api/prisma/briefing/integrity${qs}`),
      apiFetch<{
        macros: Array<{
          slug: string;
          name: string;
          regulatory_body?: string;
          subniches: Array<{ slug: string; name: string }>;
        }>;
      }>("/api/prisma/taxonomy").catch(() => ({ macros: [] })),
    ])
      .then(([sch, draft, integ, tax]) => {
        setSchema(sch);
        setTaxonomyMacros(tax.macros || []);
        setFormData(draft.values || {});
        setPercent(draft.progress?.percent || 0);
        setSavedAt(draft.saved_at);
        setWarnings(integ.warnings || []);
        setMissingRequired(integ.missing_required || []);

        const target = Math.min(
          sch.steps.length || 6,
          Math.max(draft.resume_step || 1, draft.last_step || 1)
        );
        stepRef.current = target;
        setStep(target);
      })
      .catch((err) => {
        setErrorMsg((err as Error).message || "Erro ao carregar formulário do estudo.");
      })
      .finally(() => setLoadingSchema(false));
  }, [isOpen]);

  useEffect(
    () => () => {
      if (timer.current) clearTimeout(timer.current);
    },
    []
  );

  const handleLaunchPrisma = async () => {
    if (!canAccessPersonaStudy) {
      setErrorMsg(
        "O Estudo de Persona e Dossiê PRISMA é exclusivo para assinantes. Durante o teste gratuito de 7 dias, você pode preencher o briefing e salvar o rascunho; para disparar a inteligência de mercado, ative sua assinatura."
      );
      return;
    }
    setLaunching(true);
    setErrorMsg(null);
    try {
      await flush();
      const res = await apiFetch<{
        study_id: number;
        status: string;
        depth: string;
        integrity_warnings: string[];
        queue_position?: number;
        people_ahead?: number;
        estimated_minutes?: number;
        queue_message?: string;
      }>("/api/prisma/studies", {
        method: "POST",
        body: JSON.stringify({
          depth: formData.research_depth || "essencial",
          tenant_id: activeTenantId ?? undefined,
          data_authorization:
            formData.data_authorization === "sim" || formData.data_authorization === "true"
              ? true
              : undefined,
        }),
      });

      const queueTxt = res.queue_position && res.queue_position > 1
        ? ` Estudo posicionado na fila (#${res.queue_position}) com ${res.people_ahead} à frente.`
        : ` Estudo posicionado na fila. O motor iniciará a pesquisa em instantes.`;

      onSuccess(
        `Briefing registrado (ID #${res.study_id})!${queueTxt}`
      );
      if (onStudyStarted) {
        onStudyStarted(res.study_id);
      }
      onClose();
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        onSuccess(
          err.studyId
            ? `Estudo PRISMA #${err.studyId} já está em andamento. Conectando ao acompanhamento em tempo real.`
            : "Já existe um estudo PRISMA em andamento. Conectando ao acompanhamento."
        );
        if (onStudyStarted && err.studyId) {
          onStudyStarted(err.studyId);
        }
        onClose();
        return;
      }
      setErrorMsg(
        (err as Error).message || "Erro ao disparar estudo PRISMA. Verifique os campos obrigatórios."
      );
    } finally {
      setLaunching(false);
    }
  };

  const handleSaveOnly = async () => {
    setSaving(true);
    try {
      await flush();
      onSuccess("Rascunho do briefing estratégico salvo com sucesso!");
      onClose();
    } catch (err) {
      setErrorMsg((err as Error).message || "Erro ao salvar rascunho.");
    } finally {
      setSaving(false);
    }
  };

  const currentStepData = schema?.steps.find((s) => s.step === step);
  const selectedType = formData.business_type || "servico";
  const typeMeta = schema?.business_types.find((t) => t.value === selectedType);

  const modalNode = (
    <AnimatePresence>
      <div
        className="fixed inset-0 z-[100] flex items-center justify-center p-3 sm:p-6 bg-black/70 backdrop-blur-md transition-all duration-300"
        onClick={() => {
          flush();
          onClose();
        }}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.96, y: 16 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.96, y: 16 }}
          transition={{ duration: 0.24, ease: [0.16, 1, 0.3, 1] }}
          onClick={(e) => e.stopPropagation()}
          className="w-full max-w-5xl 2xl:max-w-6xl max-h-[90vh] rounded-3xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] shadow-2xl overflow-hidden flex flex-col relative"
        >
          {/* Topo do Modal */}
          <div className="flex items-center justify-between border-b border-[var(--mz-rule)] px-6 py-5 sm:px-8 bg-[var(--mz-surface-solid)] shrink-0">
            <div className="flex items-center gap-3.5">
              <div className="w-10 h-10 rounded-2xl border border-[var(--mz-gold)] bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-gold-text)] shrink-0 shadow-xs">
                <Compass className="w-5 h-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                    Estudo do Negócio · PRISMA
                  </span>
                </div>
                <h2 className="font-abhaya text-2xl sm:text-3xl font-bold tracking-tight text-[var(--mz-text)] leading-tight">
                  Questionário do Negócio e Público
                </h2>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs font-semibold text-[var(--mz-gold-text)] hidden sm:inline px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)]">
                {percent}% preenchido
              </span>
              <button
                type="button"
                onClick={() => {
                  flush();
                  onClose();
                }}
                className="w-9 h-9 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle-hover)] transition-colors cursor-pointer shrink-0"
                title="Fechar"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Stepper Horizontal de 6 Etapas (Pills Elegantes no Padrão da Biblioteca) */}
          <div className="border-b border-[var(--mz-rule-subtle)] bg-[var(--mz-subtle)]/25 px-6 py-3 shrink-0 overflow-x-auto custom-scrollbar">
            <div className="flex items-center gap-2 min-w-max">
              {(schema?.steps || [1, 2, 3, 4, 5, 6].map((n) => ({ step: n, title: `Etapa ${n}` }))).map((s) => {
                const sNum = typeof s === "number" ? s : s.step;
                const sTitle = typeof s === "number" ? `Etapa ${s}` : s.title;
                const isCurrent = step === sNum;
                const isPast = step > sNum;

                return (
                  <button
                    key={sNum}
                    type="button"
                    onClick={() => goToStep(sNum)}
                    className={`flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer whitespace-nowrap ${
                      isCurrent
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border border-[var(--mz-gold)] shadow-xs"
                        : isPast
                        ? "bg-[var(--mz-surface)] text-[var(--mz-text)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/60"
                        : "bg-transparent text-[var(--mz-muted)] border-transparent hover:text-[var(--mz-text)]"
                    }`}
                  >
                    <span
                      className={`w-5 h-5 rounded-full text-[10px] font-bold flex items-center justify-center ${
                        isCurrent
                          ? "bg-[var(--mz-gold)] text-[#090909]"
                          : isPast
                          ? "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)]"
                          : "bg-[var(--mz-rule)] text-[var(--mz-muted)]"
                      }`}
                    >
                      {isPast ? <Check className="w-3 h-3" /> : sNum}
                    </span>
                    <span>{sTitle}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Corpo do Formulário com Scroll Customizado */}
          <div className="flex-1 overflow-y-auto p-6 sm:p-8 space-y-6 custom-scrollbar select-text">
            {loadingSchema ? (
              <div className="py-16 text-center text-xs text-[var(--mz-muted)] flex flex-col items-center justify-center gap-2">
                <RotateCw className="w-5 h-5 animate-spin text-[var(--mz-gold-text)]" />
                <p>Carregando estrutura modular do PRISMA...</p>
              </div>
            ) : currentStepData ? (
              <div className="space-y-6">
                {/* Card de Apresentação da Etapa */}
                <div className="p-5 rounded-2xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] space-y-1">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    Etapa 0{step} de 06
                  </span>
                  <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)]">
                    {currentStepData.title}
                  </h3>
                  <p className="text-xs text-[var(--mz-muted)] leading-relaxed mt-1">
                    {currentStepData.intro}
                  </p>
                </div>

                {/* Card de Diagnóstico de Integridade (Avisos de Mercado Soberanos) */}
                {warnings.length > 0 && (step === 2 || step === 1) && (
                  <div className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 text-[var(--mz-text)] text-xs space-y-2.5 shadow-xs">
                    <div className="flex items-center gap-2 font-bold text-[var(--mz-gold-text)]">
                      <Compass className="w-4 h-4 shrink-0 text-[var(--mz-gold-text)]" />
                      <span className="text-xs uppercase tracking-wider">Diagnóstico de Integridade do Briefing:</span>
                    </div>
                    <div className="space-y-2 pl-6">
                      {warnings.map((w, idx) => {
                        const msg = typeof w === "string" ? w : w.message || "";
                        const sugg = typeof w === "object" ? w.suggestion : null;
                        return (
                          <div key={idx} className="text-[11px] leading-relaxed space-y-1">
                            <p className="text-[var(--mz-text)] font-medium flex items-start gap-1.5">
                              <span className="text-[var(--mz-gold-text)] select-none">•</span>
                              <span>{msg}</span>
                            </p>
                            {sugg && (
                              <p className="text-[var(--mz-muted)] italic pl-3 border-l-2 border-[var(--mz-gold)]/40 text-[10.5px]">
                                <span className="text-[var(--mz-gold-text)] not-italic font-semibold">Sugestão: </span>
                                {sugg}
                              </p>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Grid dos Campos */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-5">
                  {currentStepData.fields.map((field) => {
                    const isOutroSelected =
                      formData.macro_niche_slug === "outro" ||
                      formData.subniche_slug === "outro";
                    if (
                      field.key === "custom_niche_label" &&
                      !isOutroSelected &&
                      !(formData.custom_niche_label || "").trim()
                    ) {
                      return null;
                    }

                    const isMissing = missingRequired.includes(field.key);
                    const val = formData[field.key] || "";

                    const label =
                      field.key === "type_specific_notes" && typeMeta
                        ? `Detalhes do Modelo (${typeMeta.label})`
                        : field.label;
                    const placeholder =
                      field.key === "type_specific_notes" && typeMeta
                        ? typeMeta.type_specific_placeholder
                        : field.placeholder;
                    const hint =
                      field.key === "type_specific_notes" && typeMeta
                        ? typeMeta.type_specific_prompt
                        : field.hint;

                    const isFullWidth =
                      field.kind === "textarea" ||
                      field.key === "data_authorization" ||
                      field.key === "custom_niche_label";

                    return (
                      <div
                        key={field.key}
                        className={`space-y-1.5 ${isFullWidth ? "md:col-span-2" : ""}`}
                      >
                        <div className="flex items-center justify-between">
                          <label className="text-xs font-bold text-[var(--mz-text)] flex items-center gap-1.5">
                            <span>{label}</span>
                            {field.required && (
                              <span className="text-[var(--mz-gold-text)] font-bold">*</span>
                            )}
                          </label>
                          {isMissing && (
                            <span className="text-[10px] text-rose-400 font-bold tracking-wide uppercase">
                              Obrigatório
                            </span>
                          )}
                        </div>

                        {field.key === "macro_niche_slug" && taxonomyMacros.length > 0 ? (
                          <select
                            value={val}
                            onChange={(e) => {
                              const mSlug = e.target.value;
                              const mObj = taxonomyMacros.find((m) => m.slug === mSlug);
                              const firstSub = mObj?.subniches?.[0];
                              updateField("macro_niche_slug", mSlug);
                              if (firstSub) {
                                updateField("subniche_slug", firstSub.slug);
                                if (firstSub.slug !== "outro" && !formData.niche) {
                                  updateField("niche", firstSub.name);
                                }
                              }
                            }}
                            className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:border-[var(--mz-gold)] focus:outline-none focus:ring-1 focus:ring-[var(--mz-gold)]/30 transition-all cursor-pointer"
                          >
                            <option value="">Selecione o Macro-Nicho (16 setores + Outro)...</option>
                            {taxonomyMacros.map((m) => (
                              <option key={m.slug} value={m.slug}>
                                {m.name}
                              </option>
                            ))}
                          </select>
                        ) : field.key === "subniche_slug" && taxonomyMacros.length > 0 ? (
                          <select
                            value={val}
                            onChange={(e) => {
                              const sSlug = e.target.value;
                              updateField("subniche_slug", sSlug);
                              const mObj = taxonomyMacros.find((m) => m.slug === formData.macro_niche_slug);
                              const sObj = mObj?.subniches.find((s) => s.slug === sSlug);
                              if (sSlug !== "outro" && sObj) {
                                updateField("niche", sObj.name);
                              }
                            }}
                            className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:border-[var(--mz-gold)] focus:outline-none focus:ring-1 focus:ring-[var(--mz-gold)]/30 transition-all cursor-pointer"
                          >
                            <option value="">Selecione o Subnicho Micro...</option>
                            {(
                              taxonomyMacros.find((m) => m.slug === formData.macro_niche_slug)?.subniches ||
                              [{ slug: "outro", name: "Outro (especificar abaixo)" }]
                            ).map((s) => (
                              <option key={s.slug} value={s.slug}>
                                {s.name}
                              </option>
                            ))}
                          </select>
                        ) : field.kind === "select" ? (
                          <select
                            value={val}
                            onChange={(e) => updateField(field.key, e.target.value)}
                            className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:border-[var(--mz-gold)] focus:outline-none focus:ring-1 focus:ring-[var(--mz-gold)]/30 transition-all cursor-pointer"
                          >
                            <option value="">Selecione uma opção...</option>
                            {field.options.map((opt) => (
                              <option key={opt.value} value={opt.value}>
                                {opt.label}
                              </option>
                            ))}
                          </select>
                        ) : field.kind === "textarea" ? (
                          <textarea
                            rows={field.rows || 3}
                            value={val}
                            placeholder={placeholder}
                            onChange={(e) => updateField(field.key, e.target.value)}
                            className="w-full px-4 py-3 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder-[var(--mz-muted)]/60 focus:border-[var(--mz-gold)] focus:outline-none focus:ring-1 focus:ring-[var(--mz-gold)]/30 transition-all resize-none leading-relaxed"
                          />
                        ) : field.kind === "checkbox" ? (
                          <label className="flex items-start gap-3 p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] cursor-pointer hover:border-[var(--mz-gold)]/60 transition-colors">
                            <input
                              type="checkbox"
                              checked={val === "sim" || val === "true"}
                              onChange={(e) =>
                                updateField(field.key, e.target.checked ? "sim" : "nao")
                              }
                              className="mt-0.5 rounded border-[var(--mz-rule)] text-[var(--mz-gold)] focus:ring-0 cursor-pointer"
                            />
                            <div className="text-xs">
                              <span className="font-bold text-[var(--mz-text)] block">
                                {field.label}
                              </span>
                              <span className="text-[11px] text-[var(--mz-muted)] leading-relaxed mt-0.5 block">
                                {field.hint}
                              </span>
                            </div>
                          </label>
                        ) : (
                          <input
                            type="text"
                            value={val}
                            placeholder={placeholder}
                            onChange={(e) => updateField(field.key, e.target.value)}
                            className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder-[var(--mz-muted)]/60 focus:border-[var(--mz-gold)] focus:outline-none focus:ring-1 focus:ring-[var(--mz-gold)]/30 transition-all"
                          />
                        )}

                        {field.hint && field.kind !== "checkbox" && (
                          <p className="text-[10px] text-[var(--mz-muted)] leading-relaxed pl-1">
                            {hint}
                          </p>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            ) : null}

            {errorMsg && (
              <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
                {errorMsg}
              </div>
            )}
          </div>

          {/* Rodapé do Modal (Padrão de Botões da Biblioteca) */}
          <div className="flex items-center justify-between border-t border-[var(--mz-rule)] px-6 py-4 sm:px-8 bg-[var(--mz-surface-solid)] shrink-0">
            <div className="flex items-center gap-2">
              {step > 1 && (
                <button
                  type="button"
                  onClick={() => goToStep(step - 1)}
                  className="mz-btn-secondary px-4 py-2 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Anterior</span>
                </button>
              )}
              <button
                type="button"
                onClick={handleSaveOnly}
                disabled={saving}
                className="mz-btn-secondary px-4 py-2 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              >
                <Save className="w-3.5 h-3.5" />
                <span>{saving ? "Salvando..." : "Salvar Rascunho"}</span>
              </button>
            </div>

            <div className="flex items-center gap-3">
              {step < (schema?.steps.length || 6) ? (
                <button
                  type="button"
                  onClick={() => goToStep(step + 1)}
                  className="mz-btn-primary px-5 py-2 text-xs font-bold inline-flex items-center gap-2 cursor-pointer shadow-xs"
                >
                  <span>Próxima Etapa</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleLaunchPrisma}
                  disabled={launching}
                  className="mz-btn-primary px-6 py-2.5 text-xs font-bold inline-flex items-center gap-2 cursor-pointer shadow-md bg-[var(--mz-gold)] text-[#090909] hover:brightness-110"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>{launching ? "Gerando Estudo..." : "Gerar Estudo do Negócio"}</span>
                </button>
              )}
            </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );

  if (!isOpen || !mounted) return null;

  return createPortal(modalNode, document.body);
}
