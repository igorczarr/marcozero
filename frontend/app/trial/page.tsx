"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useSignIn } from "@clerk/nextjs/legacy";
import {
  Mail,
  Lock,
  User,
  Building,
  Compass,
  ArrowRight,
  RotateCw,
  CheckCircle2,
  Clock,
  ShieldCheck,
  ExternalLink,
} from "lucide-react";

const PLAN_LABELS: Record<
  string,
  { name: string; monthly: number; annualTotal: number; isConsulting: boolean }
> = {
  pro: {
    name: "Marco Zero · Pro",
    monthly: 49,
    annualTotal: 490,
    isConsulting: false,
  },
  growth: {
    name: "Marco Zero · Crescimento",
    monthly: 147,
    annualTotal: 1470,
    isConsulting: false,
  },
  crescimento: {
    name: "Marco Zero · Crescimento",
    monthly: 147,
    annualTotal: 1470,
    isConsulting: false,
  },
  partner: {
    name: "Marco Zero · Partner (Agências)",
    monthly: 297,
    annualTotal: 2970,
    isConsulting: false,
  },
  consultoria_avulsa: {
    name: "Consultoria Estratégica Avulsa",
    monthly: 1000,
    annualTotal: 1000,
    isConsulting: true,
  },
  consultoria_anual: {
    name: "Consultoria Estratégica Avulsa",
    monthly: 1000,
    annualTotal: 1000,
    isConsulting: true,
  },
  studio: {
    name: "Consultoria Estratégica Avulsa",
    monthly: 1000,
    annualTotal: 1000,
    isConsulting: true,
  },
};

function TrialSignupForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { isLoaded: isSignInLoaded, signIn: clerkSignIn } = useSignIn();
  const [googleLoading, setGoogleLoading] = useState(false);
  const selectedPlanId = (searchParams.get("plan") || "growth").toLowerCase();
  const selectedPlan = PLAN_LABELS[selectedPlanId] || PLAN_LABELS.growth;
  const rawCycle = searchParams.get("cycle");
  const selectedCycle = selectedPlan.isConsulting
    ? "annual"
    : rawCycle === "annual"
    ? "annual"
    : "monthly";

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [niche, setNiche] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [success, setSuccess] = useState(false);
  const [directAsaasUrl, setDirectAsaasUrl] = useState<string | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", "sovereign");
    }
    if (!selectedPlan) return;
    fetch(`${API_URL}/api/billing/checkout/${selectedPlanId}?cycle=${selectedCycle}`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.is_asaas_direct && data?.checkout_url) {
          setDirectAsaasUrl(data.checkout_url);
        }
      })
      .catch(() => {});
  }, [API_URL, selectedPlan, selectedPlanId, selectedCycle]);

  const handleClerkGoogleTrial = async () => {
    setErrorMsg("");
    if (!isSignInLoaded || !clerkSignIn) {
      setErrorMsg("Inicializando autenticação segura via Clerk...");
      return;
    }
    setGoogleLoading(true);
    try {
      await clerkSignIn.authenticateWithRedirect({
        strategy: "oauth_google",
        redirectUrl: "/login/sso-callback",
        redirectUrlComplete: "/login?clerk_sync=1",
      });
    } catch (err: any) {
      setErrorMsg(
        err?.errors?.[0]?.longMessage ||
          err?.errors?.[0]?.message ||
          "Não foi possível conectar com Google via Clerk."
      );
      setGoogleLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");
    setLoading(true);

    try {
      const res = await fetch(`${API_URL}/api/billing/start-trial`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: name.trim(),
          email: email.trim().toLowerCase(),
          password,
          business_name: businessName.trim() || undefined,
          niche: niche.trim() || undefined,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Erro ao cadastrar conta de teste.");
      }

      if (typeof window !== "undefined") {
        localStorage.setItem("orion_token", data.access_token);
        sessionStorage.setItem("orion_token", data.access_token);
        if (data.user) {
          localStorage.setItem("marco_zero_current_user", JSON.stringify(data.user));
        }
      }

      setSuccess(true);
      setTimeout(() => {
        router.push("/dashboard");
      }, 1100);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Não foi possível criar o acesso de teste.";
      setErrorMsg(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F3EFE6] text-[#261810] flex flex-col items-center justify-center p-4 sm:p-6 font-montserrat selection:bg-[#C7A96F] selection:text-[#090909]">
      <div className="w-full max-w-md mb-5 flex items-center justify-between">
        <Link
          href="/"
          className="font-abhaya text-2xl font-bold tracking-tight text-[#261810]"
        >
          marco zero.
        </Link>
        <Link
          href="/login"
          className="text-xs font-semibold text-[#6E5D4F] hover:text-[#261810] transition-colors"
        >
          Já sou cliente →
        </Link>
      </div>

      <main className="w-full max-w-md">
        <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 p-7 sm:p-8 shadow-[0_24px_60px_-24px_rgba(38,24,16,0.14)]">
          <div className="text-center pb-5 mb-5 border-b border-[#3E2B1E]/10">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#C7A96F]/16 border border-[#C7A96F]/40 text-[#8A6832] font-mono text-[10px] font-bold uppercase tracking-wider mb-3">
              <Clock className="w-3 h-3" /> Teste Gratuito de 7 Dias
            </span>
            <h1 className="font-abhaya text-3xl font-bold text-[#090909] tracking-tight">
              Comece no Marco Zero
            </h1>
            <p className="text-xs text-[#6E5D4F] mt-1.5 leading-relaxed">
              Crie sua conta em 30 segundos. Sem cartão de crédito e com acesso imediato à plataforma.
            </p>

            {selectedPlan && (
              <div className="mt-4 p-3 rounded-2xl bg-[#FAF8F4] border border-[#C7A96F]/35 text-left flex items-center justify-between gap-3">
                <div>
                  <div className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-semibold">
                    {selectedPlan.isConsulting
                      ? "Serviço High-Ticket · Pagamento Único"
                      : "Assinatura de Software · 7 Dias Livres"}
                  </div>
                  <div className="text-xs font-bold text-[#261810] mt-0.5">
                    {selectedPlan.name} ·{" "}
                    <span className="font-mono">
                      {selectedPlan.isConsulting
                        ? `R$ ${selectedPlan.annualTotal.toLocaleString("pt-BR")} único`
                        : selectedCycle === "annual"
                        ? `R$ ${selectedPlan.annualTotal.toLocaleString("pt-BR")}/ano`
                        : `R$ ${selectedPlan.monthly.toLocaleString("pt-BR")}/mês`}
                    </span>
                  </div>
                </div>
                {directAsaasUrl && (
                  <a
                    href={directAsaasUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="shrink-0 inline-flex items-center gap-1 px-3 py-1.5 rounded-full bg-[#261810] text-[#FAF8F4] text-[10px] font-semibold hover:bg-[#3E2B1E] transition-colors"
                  >
                    {selectedPlan.isConsulting ? "Contratar Consultoria" : "Assinar direto"}
                    <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
            )}
          </div>

          {errorMsg && (
            <div className="mb-4 p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs text-center font-medium">
              {errorMsg}
            </div>
          )}

          {success ? (
            <div className="py-8 text-center space-y-3">
              <CheckCircle2 className="w-12 h-12 text-emerald-700 mx-auto" />
              <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                Acesso Liberado!
              </h3>
              <p className="text-xs text-[#6E5D4F]">
                Abrindo seu Estudo de Público, Radar de Mercado e Estúdio de Conteúdo...
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <button
                type="button"
                onClick={handleClerkGoogleTrial}
                disabled={googleLoading || loading}
                className="w-full py-2.5 px-4 rounded-xl bg-[#FAF8F4] hover:bg-[#F3EFE6] border border-[#3E2B1E]/20 hover:border-[#8A6832] text-xs font-semibold text-[#261810] transition-all flex items-center justify-center gap-2.5 cursor-pointer disabled:opacity-50"
              >
                {googleLoading ? (
                  <RotateCw className="w-4 h-4 animate-spin text-[#8A6832]" />
                ) : (
                  <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
                    <path fill="#4285F4" d="M23.745 12.27c0-.79-.07-1.54-.19-2.27h-11.3v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"/>
                    <path fill="#34A853" d="M12.255 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96h-3.98v3.09C3.515 21.3 7.565 24 12.255 24z"/>
                    <path fill="#FBBC05" d="M5.525 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62h-3.98a11.86 11.86 0 0 0 0 10.76l3.98-3.09z"/>
                    <path fill="#EA4335" d="M12.255 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C18.205 1.19 15.495 0 12.255 0c-4.69 0-8.74 2.7-10.71 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"/>
                  </svg>
                )}
                <span>{googleLoading ? "Conectando..." : "Entrar rápido com Google"}</span>
              </button>

              <div className="px-3 py-2 rounded-xl bg-[#FAF8F4] border border-[#C7A96F]/30 text-[11px] text-[#6E5D4F] text-center leading-relaxed">
                <strong className="text-[#261810]">Dica importante:</strong> use o mesmo e-mail
                que você informar (ou informou) na compra no Asaas para liberar seu plano
                automaticamente. Outros e-mails recebem 7 dias gratuitos.
              </div>

              <div className="flex items-center gap-2.5">
                <div className="h-px flex-1 bg-[#3E2B1E]/10" />
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F]">
                  ou cadastre por e-mail
                </span>
                <div className="h-px flex-1 bg-[#3E2B1E]/10" />
              </div>

              <form onSubmit={handleSubmit} className="space-y-3.5">
              <div>
                <label className="block font-mono text-[10px] font-semibold uppercase tracking-wider text-[#6E5D4F] mb-1">
                  Seu Nome
                </label>
                <div className="relative">
                  <User className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Ex: Ana Paula Mendes"
                    className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-sm text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                  />
                </div>
              </div>

              <div>
                <label className="block font-mono text-[10px] font-semibold uppercase tracking-wider text-[#6E5D4F] mb-1">
                  E-mail Profissional
                </label>
                <div className="relative">
                  <Mail className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="voce@empresa.com.br"
                    className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-sm text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-mono text-[10px] font-semibold uppercase tracking-wider text-[#6E5D4F] mb-1">
                    Marca / Projeto
                  </label>
                  <div className="relative">
                    <Building className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      value={businessName}
                      onChange={(e) => setBusinessName(e.target.value)}
                      placeholder="Ex: Studio Atlas"
                      className="w-full pl-10 pr-3 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-sm text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                    />
                  </div>
                </div>

                <div>
                  <label className="block font-mono text-[10px] font-semibold uppercase tracking-wider text-[#6E5D4F] mb-1">
                    Nicho Principal
                  </label>
                  <div className="relative">
                    <Compass className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      value={niche}
                      onChange={(e) => setNiche(e.target.value)}
                      placeholder="Ex: Marketing & Gestão"
                      className="w-full pl-10 pr-3 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-sm text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                    />
                  </div>
                </div>
              </div>

              <div>
                <label className="block font-mono text-[10px] font-semibold uppercase tracking-wider text-[#6E5D4F] mb-1">
                  Crie uma Senha
                </label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-[#8A6832] absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Mínimo 6 caracteres"
                    className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-[#FAF8F4] border border-[#3E2B1E]/15 text-sm text-[#261810] placeholder:text-[#6E5D4F]/60 focus:outline-none focus:border-[#8A6832]"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full mt-2 py-3.5 px-5 rounded-full bg-[#261810] hover:bg-[#3E2B1E] disabled:opacity-60 text-[#FAF8F4] text-xs font-bold inline-flex items-center justify-center gap-2 transition-all cursor-pointer"
              >
                {loading ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin" />
                    Criando seu ambiente...
                  </>
                ) : (
                  <>
                    Iniciar 7 dias gratuitos
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>

              <div className="pt-3 flex items-center justify-center gap-2 text-[11px] text-[#6E5D4F]">
                <ShieldCheck className="w-3.5 h-3.5 text-[#8A6832]" />
                <span>Dados protegidos · LGPD · Cancele quando quiser</span>
              </div>
            </form>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default function TrialSignupPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-[#F3EFE6] flex items-center justify-center text-xs text-[#6E5D4F]">
          Carregando cadastro...
        </div>
      }
    >
      <TrialSignupForm />
    </Suspense>
  );
}
