"use client";

import React, {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
} from "react";
import {
  AlertTriangle,
  Lock,
  ExternalLink,
  RefreshCw,
  Clock,
  Compass,
  ArrowRight,
  ShieldAlert,
  Link2,
  X,
  CheckCircle2,
  Mail,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export interface BillingStatusData {
  user_id: number;
  tenant_id: number | null;
  role: string;
  is_staff?: boolean;
  is_consulting?: boolean;
  tier: string;
  billing_status: string;
  is_active: boolean;
  can_access: boolean;
  enforced_block?: boolean;
  paid_until: string | null;
  overdue_since: string | null;
  days_left: number;
  trial_days_left: number;
  last_invoice_url: string | null;
  features: string[];
}

interface BillingContextValue {
  billing: BillingStatusData | null;
  loading: boolean;
  isSuspended: boolean;
  isGrace: boolean;
  isTrial: boolean;
  canAccessLinkpage: boolean;
  canAccessPersonaStudy: boolean;
  canAccessFullLibrary: boolean;
  syncBilling: () => Promise<void>;
}

const BillingContext = createContext<BillingContextValue>({
  billing: null,
  loading: true,
  isSuspended: false,
  isGrace: false,
  isTrial: false,
  canAccessLinkpage: true,
  canAccessPersonaStudy: true,
  canAccessFullLibrary: true,
  syncBilling: async () => {},
});

export const useBilling = () => useContext(BillingContext);

export function BillingGateProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [billing, setBilling] = useState<BillingStatusData | null>(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [showClaimModal, setShowClaimModal] = useState(false);
  const [claimEmail, setClaimEmail] = useState("");
  const [claiming, setClaiming] = useState(false);
  const [claimFeedback, setClaimFeedback] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);
  const [suspendedEventData, setSuspendedEventData] = useState<{
    code?: string;
    detail?: string;
    invoice_url?: string | null;
  } | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const fetchStatus = useCallback(async () => {
    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") ||
            sessionStorage.getItem("orion_token")
          : null;
      if (!token) {
        setLoading(false);
        return;
      }

      const res = await fetch(`${API_URL}/api/billing/status`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (res.ok) {
        const raw = await res.json();
        const nestedAccess = raw?.access || {};
        const isStaffUser = Boolean(
          raw?.is_staff ||
            nestedAccess?.is_staff ||
            raw?.tier === "staff" ||
            nestedAccess?.tier === "staff" ||
            ["admin", "analyst", "manager", "gestor"].includes(
              String(raw?.role || "").toLowerCase()
            )
        );
        const resolvedTier = String(raw?.tier || nestedAccess?.tier || "legacy");
        const resolvedStatus = isStaffUser
          ? "active"
          : String(raw?.billing_status || nestedAccess?.status || "active");
        const resolvedCanAccess = isStaffUser
          ? true
          : typeof raw?.can_access === "boolean"
          ? raw.can_access
          : !Boolean(nestedAccess?.enforced_block);

        const data: BillingStatusData = {
          user_id: raw?.user_id || 0,
          tenant_id: raw?.tenant_id ?? null,
          role: raw?.role || (isStaffUser ? "admin" : "client"),
          is_staff: isStaffUser,
          is_consulting: Boolean(raw?.is_consulting ?? nestedAccess?.is_consulting),
          tier: resolvedTier,
          billing_status: resolvedStatus,
          is_active: resolvedCanAccess,
          can_access: resolvedCanAccess,
          enforced_block: isStaffUser ? false : Boolean(raw?.enforced_block ?? nestedAccess?.enforced_block),
          paid_until: raw?.paid_until ?? nestedAccess?.paid_until ?? null,
          overdue_since: raw?.overdue_since ?? nestedAccess?.overdue_since ?? null,
          days_left: raw?.days_left ?? nestedAccess?.trial_days_left ?? 0,
          trial_days_left: raw?.trial_days_left ?? nestedAccess?.trial_days_left ?? 7,
          last_invoice_url: raw?.last_invoice_url ?? nestedAccess?.invoice_url ?? null,
          features: raw?.features ?? nestedAccess?.features ?? [],
        };

        setBilling(data);
        if (!isStaffUser && !data.can_access) {
          setSuspendedEventData({
            code:
              data.tier === "trial" && data.billing_status !== "active"
                ? "TRIAL_EXPIRED"
                : "BILLING_SUSPENDED",
            detail:
              data.tier === "trial"
                ? "Período de teste gratuito expirou."
                : "Assinatura suspensa por regularização financeira.",
            invoice_url: data.last_invoice_url,
          });
        } else {
          setSuspendedEventData(null);
        }
      } else if (res.status === 402) {
        const errJson = await res.json().catch(() => ({}));
        setSuspendedEventData({
          code: errJson.code || "BILLING_SUSPENDED",
          detail: errJson.detail,
          invoice_url: errJson.invoice_url,
        });
      }
    } catch {
      // Fallback silencioso para não quebrar a tela offline
    } finally {
      setLoading(false);
    }
  }, [API_URL]);

  const syncBilling = useCallback(async () => {
    setSyncing(true);
    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") ||
            sessionStorage.getItem("orion_token")
          : null;
      if (!token) return;

      const res = await fetch(`${API_URL}/api/billing/sync`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        await fetchStatus();
      }
    } catch {
      // Erro de rede
    } finally {
      setSyncing(false);
    }
  }, [API_URL, fetchStatus]);

  const handleClaimPurchase = async (e: React.FormEvent) => {
    e.preventDefault();
    const clean = claimEmail.trim().toLowerCase();
    if (!clean) return;
    setClaiming(true);
    setClaimFeedback(null);

    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") ||
            sessionStorage.getItem("orion_token")
          : null;
      if (!token) throw new Error("Sessão não encontrada. Faça login novamente.");

      const res = await fetch(`${API_URL}/api/billing/claim-purchase`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ purchase_email: clean }),
      });

      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(
          data?.detail ||
            "Não encontramos uma compra confirmada no Asaas para este e-mail."
        );
      }

      setClaimFeedback({
        type: "success",
        text: data?.message || "Compra localizada! Seu plano foi liberado imediatamente.",
      });
      await fetchStatus();
      setTimeout(() => {
        setShowClaimModal(false);
        setClaimEmail("");
        setClaimFeedback(null);
      }, 1400);
    } catch (err: any) {
      setClaimFeedback({
        type: "error",
        text: err?.message || "Não foi possível vincular a compra.",
      });
    } finally {
      setClaiming(false);
    }
  };

  useEffect(() => {
    fetchStatus();

    const handleSuspended = (e: any) => {
      if (e?.detail) {
        setSuspendedEventData(e.detail);
      }
    };

    window.addEventListener("marco_zero_billing_suspended", handleSuspended);
    return () => {
      window.removeEventListener(
        "marco_zero_billing_suspended",
        handleSuspended
      );
    };
  }, [fetchStatus]);

  const isStaff = Boolean(
    billing?.is_staff ||
      billing?.tier === "staff" ||
      ["admin", "analyst", "manager", "gestor"].includes(
        String(billing?.role || "").toLowerCase()
      )
  );

  const isSuspended =
    !isStaff &&
    Boolean(
      suspendedEventData ||
        (billing && (!billing.can_access || billing.billing_status === "suspended"))
    );

  const isGrace = !isStaff && Boolean(billing && billing.billing_status === "grace");
  const isTrial = !isStaff && Boolean(billing && billing.tier === "trial");

  const features = billing?.features || [];
  const canAccessLinkpage = features.includes("linkpage");
  const canAccessPersonaStudy = features.includes("persona_study");
  const canAccessFullLibrary = features.includes("library_full");

  const invoiceUrl =
    suspendedEventData?.invoice_url || billing?.last_invoice_url || null;

  const isTrialExpired =
    suspendedEventData?.code === "TRIAL_EXPIRED" ||
    (billing?.tier === "trial" && !billing?.can_access);

  return (
    <BillingContext.Provider
      value={{
        billing,
        loading,
        isSuspended,
        isGrace,
        isTrial,
        canAccessLinkpage,
        canAccessPersonaStudy,
        canAccessFullLibrary,
        syncBilling,
      }}
    >
      {/* 1. Faixa de Carência (Grace Period) */}
      {!isSuspended && isGrace && (
        <div className="w-full bg-amber-500/15 border-b border-amber-500/30 px-4 py-2.5 text-xs text-amber-200 flex flex-wrap items-center justify-between gap-3 sticky top-0 z-40 backdrop-blur-md">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />
            <span>
              <strong>Aviso de Fatura Pendente:</strong> Identificamos que a
              fatura da sua assinatura no Asaas está em aberto. Seu acesso está
              em período de carência.
            </span>
          </div>
          <div className="flex items-center gap-2">
            {invoiceUrl && (
              <a
                href={invoiceUrl}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-500 text-black font-semibold text-[11px] hover:bg-amber-400 transition-colors"
              >
                <span>Pagar Fatura</span>
                <ExternalLink className="w-3 h-3" />
              </a>
            )}
            <button
              onClick={syncBilling}
              disabled={syncing}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-white/10 hover:bg-white/20 text-white font-medium text-[11px] transition-colors"
            >
              <RefreshCw
                className={`w-3 h-3 ${syncing ? "animate-spin" : ""}`}
              />
              <span>{syncing ? "Verificando..." : "Já paguei"}</span>
            </button>
          </div>
        </div>
      )}

      {/* 2. Faixa de Trial de 7 Dias + Vínculo de Compra por Outro E-mail */}
      {!isSuspended && isTrial && (
        <div className="w-full bg-[#141b2d] border-b border-[var(--mz-gold)]/30 px-4 py-2 text-xs text-zinc-300 flex flex-wrap items-center justify-between gap-3 sticky top-0 z-40 backdrop-blur-md">
          <div className="flex items-center gap-2">
            <Clock className="w-4 h-4 text-[var(--mz-gold)] shrink-0" />
            <span>
              <strong className="text-[var(--mz-gold-text)]">
                Teste Gratuito (7 dias):
              </strong>{" "}
              Restam{" "}
              <span className="font-bold text-white">
                {billing?.trial_days_left ?? 7} dias
              </span>{" "}
              gratuitos. Se você já assinou usando outro e-mail no Asaas, vincule sua compra ao lado.
            </span>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <button
              type="button"
              onClick={() => {
                setClaimFeedback(null);
                setShowClaimModal(true);
              }}
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/10 hover:bg-white/20 text-white font-semibold text-[11px] transition-colors cursor-pointer border border-white/15"
            >
              <Link2 className="w-3 h-3 text-[var(--mz-gold)]" />
              <span>Comprou com outro e-mail? Vincular</span>
            </button>
            <a
              href="/#planos"
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--mz-gold)] text-black font-bold text-[11px] hover:brightness-110 transition-all shadow-sm"
            >
              <Compass className="w-3 h-3 text-black" />
              <span>Ativar Assinatura Completa</span>
              <ArrowRight className="w-3 h-3" />
            </a>
          </div>
        </div>
      )}

      {/* 3. Tela Cheia / Modal Bloqueante de Suspensão / Inadimplência / Trial Expirado */}
      <AnimatePresence>
        {isSuspended && (
          <div className="fixed inset-0 z-[999] bg-[#07090e]/95 backdrop-blur-xl flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.3 }}
              className="max-w-xl w-full rounded-3xl bg-[#0c1018] border border-[var(--mz-rule)] p-8 sm:p-10 shadow-2xl relative overflow-hidden"
            >
              {/* Luz sutil de fundo */}
              <div className="absolute top-0 right-0 w-64 h-64 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />
              <div className="absolute bottom-0 left-0 w-64 h-64 bg-red-500/10 rounded-full blur-3xl pointer-events-none" />

              <div className="relative z-10 flex flex-col items-center text-center">
                <div
                  className={`w-16 h-16 rounded-2xl flex items-center justify-center mb-6 border ${
                    isTrialExpired
                      ? "bg-[var(--mz-gold)]/10 border-[var(--mz-gold)]/30 text-[var(--mz-gold)]"
                      : "bg-red-500/10 border-red-500/30 text-red-400"
                  }`}
                >
                  {isTrialExpired ? (
                    <Clock className="w-8 h-8" />
                  ) : (
                    <ShieldAlert className="w-8 h-8" />
                  )}
                </div>

                <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] mb-2 block">
                  {isTrialExpired
                    ? "Avaliação Gratuita Finalizada"
                    : "Regularização de Acesso · Marco Zero"}
                </span>

                <h2 className="font-abhaya text-3xl sm:text-4xl font-bold text-white mb-4 leading-tight">
                  {isTrialExpired
                    ? "Seu período de teste de 7 dias chegou ao fim"
                    : "Acesso temporariamente suspenso"}
                </h2>

                <p className="text-sm text-zinc-300 max-w-md leading-relaxed mb-8">
                  {isTrialExpired
                    ? "Para continuar usando o Marco Zero, com acesso ao estudo completo de público, biblioteca de modelos e acompanhamento estratégico, ative sua assinatura agora."
                    : "Identificamos uma fatura pendente da sua assinatura no sistema financeiro Asaas. Assim que o pagamento for registrado, seu acesso será liberado imediatamente."}
                </p>

                <div className="flex flex-col sm:flex-row items-center gap-3 w-full justify-center">
                  {invoiceUrl && !isTrialExpired ? (
                    <a
                      href={invoiceUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-full bg-[var(--mz-gold)] text-black font-bold text-sm hover:brightness-110 transition-all shadow-lg shadow-[var(--mz-gold)]/20"
                    >
                      <span>Abrir Fatura no Asaas (Pix / Cartão / Boleto)</span>
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  ) : (
                    <a
                      href="/#planos"
                      className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-full bg-[var(--mz-gold)] text-black font-bold text-sm hover:brightness-110 transition-all shadow-lg"
                    >
                      <Compass className="w-4 h-4" />
                      <span>
                        {isTrialExpired
                          ? "Ativar o Marco Zero Agora"
                          : "Ver Planos e Regularizar Acesso"}
                      </span>
                    </a>
                  )}

                  {isTrialExpired ? (
                    <button
                      type="button"
                      onClick={() => {
                        setClaimFeedback(null);
                        setShowClaimModal(true);
                      }}
                      className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-5 py-3.5 rounded-full bg-white/5 border border-white/15 hover:bg-white/10 text-white font-medium text-sm transition-colors cursor-pointer"
                    >
                      <Link2 className="w-4 h-4 text-[var(--mz-gold)]" />
                      <span>Já comprei com outro e-mail</span>
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={syncBilling}
                      disabled={syncing}
                      className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-5 py-3.5 rounded-full bg-white/5 border border-white/10 hover:bg-white/10 text-white font-medium text-sm transition-colors cursor-pointer"
                    >
                      <RefreshCw
                        className={`w-4 h-4 ${syncing ? "animate-spin" : ""}`}
                      />
                      <span>
                        {syncing ? "Consultando Asaas..." : "Já paguei, verificar"}
                      </span>
                    </button>
                  )}
                </div>

                <div className="mt-8 pt-6 border-t border-white/5 w-full text-center">
                  <p className="text-[11px] text-zinc-300">
                    Dúvidas ou planos corporativos via CNPJ? Entre em contato
                    diretamente com o time financeiro do Marco Zero.
                  </p>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* 4. Modal Compacto de Vínculo de Compra Asaas <-> Login Clerk */}
      <AnimatePresence>
        {showClaimModal && (
          <div className="fixed inset-0 z-[1000] bg-black/70 backdrop-blur-md flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.96, y: 12 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.96 }}
              className="max-w-md w-full rounded-3xl bg-[#FAF8F4] text-[#261810] border border-[#C7A96F]/45 p-6 sm:p-7 shadow-2xl relative"
            >
              <button
                type="button"
                onClick={() => setShowClaimModal(false)}
                className="absolute top-4 right-4 p-1.5 rounded-full text-[#6E5D4F] hover:text-[#261810] hover:bg-[#3E2B1E]/5 transition-colors cursor-pointer"
                aria-label="Fechar"
              >
                <X className="w-4 h-4" />
              </button>

              <div className="mb-4">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#C7A96F]/15 text-[#8A6832] font-mono text-[10px] font-bold uppercase tracking-wider mb-2">
                  <Link2 className="w-3 h-3" /> Vincular Assinatura
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[#261810]">
                  Vincular Compra ao seu Login
                </h3>
                <p className="text-xs text-[#6E5D4F] mt-1 leading-relaxed">
                  Entrou no Clerk com um e-mail diferente do checkout? Informe o{" "}
                  <strong className="text-[#261810]">e-mail usado na compra no Asaas</strong>{" "}
                  para transferir seu plano ativo imediatamente para esta conta.
                </p>
              </div>

              {claimFeedback && (
                <div
                  className={`mb-4 p-3 rounded-xl text-xs flex items-start gap-2 ${
                    claimFeedback.type === "success"
                      ? "bg-emerald-50 border border-emerald-200 text-emerald-800"
                      : "bg-red-50 border border-red-200 text-red-700"
                  }`}
                >
                  {claimFeedback.type === "success" ? (
                    <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5 text-emerald-600" />
                  ) : (
                    <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-red-500" />
                  )}
                  <span>{claimFeedback.text}</span>
                </div>
              )}

              <form onSubmit={handleClaimPurchase} className="space-y-3.5">
                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[#6E5D4F] mb-1">
                    E-mail utilizado na compra (Asaas)
                  </label>
                  <div className="relative">
                    <Mail className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                    <input
                      type="email"
                      required
                      autoFocus
                      value={claimEmail}
                      onChange={(e) => setClaimEmail(e.target.value)}
                      disabled={claiming}
                      placeholder="email.da.compra@dominio.com.br"
                      className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-white border border-[#3E2B1E]/20 text-xs text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={claiming || !claimEmail.trim()}
                  className="w-full py-2.5 rounded-xl bg-[#261810] hover:bg-[#3E2B1E] text-[#FAF8F4] text-xs font-bold uppercase tracking-wider transition-colors flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
                >
                  {claiming ? (
                    <>
                      <RefreshCw className="w-3.5 h-3.5 animate-spin text-[#C7A96F]" />
                      <span>Localizando pagamento...</span>
                    </>
                  ) : (
                    <>
                      <span>Localizar e Liberar Plano</span>
                      <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
                    </>
                  )}
                </button>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* Conteúdo Normal da Aplicação */}
      {children}
    </BillingContext.Provider>
  );
}
