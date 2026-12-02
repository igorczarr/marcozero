"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Lock, CheckCircle2, AlertCircle, ArrowRight, Eye, EyeOff, ShieldCheck } from "lucide-react";

function ActivationForm() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const token = searchParams.get("token") || "";

  const [loading, setLoading] = useState(true);
  const [valid, setValid] = useState(false);
  const [userName, setUserName] = useState("");
  const [userEmail, setUserEmail] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState("");

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    if (!token) {
      setLoading(false);
      setValid(false);
      setErrorMessage("Nenhum token de ativação foi informado na URL.");
      return;
    }

    const checkToken = async () => {
      try {
        const res = await fetch(`${API_URL}/api/auth/validate-activation-token?token=${encodeURIComponent(token)}`);
        const data = await res.json();
        if (data.valid) {
          setValid(true);
          setUserName(data.name || "");
          setUserEmail(data.email || "");
        } else {
          setValid(false);
          setErrorMessage(data.error || "Link de ativação inválido ou expirado.");
        }
      } catch (err) {
        setValid(false);
        setErrorMessage("Erro ao validar token. Verifique sua conexão e tente novamente.");
      } finally {
        setLoading(false);
      }
    };

    checkToken();
  }, [token, API_URL]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError("");

    if (password.length < 8) {
      setSubmitError("A senha deve ter no mínimo 8 caracteres.");
      return;
    }

    if (password !== confirmPassword) {
      setSubmitError("As senhas digitadas não coincidem.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await fetch(`${API_URL}/api/auth/activate-account`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, password }),
      });

      const data = await res.json();
      if (!res.ok) {
        setSubmitError(data.detail || "Erro ao ativar conta. Tente novamente.");
        setSubmitting(false);
        return;
      }

      // Salva o token de sessão autenticado
      if (data.access_token) {
        localStorage.setItem("orion_token", data.access_token);
        sessionStorage.setItem("orion_token", data.access_token);
      }

      // Redireciona imediatamente para o Dashboard
      router.push("/dashboard");
    } catch (err) {
      setSubmitError("Falha de rede ao ativar conta. Tente novamente.");
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] text-center">
        <div className="w-12 h-12 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin mb-4" />
        <p className="text-[#9CA3AF] text-sm">Validando sua chave de ativação segura...</p>
      </div>
    );
  }

  if (!valid) {
    return (
      <div className="bg-[#0B101E] border border-red-500/30 rounded-2xl p-8 max-w-md w-full mx-auto text-center shadow-2xl">
        <div className="w-14 h-14 bg-red-500/10 border border-red-500/20 rounded-full flex items-center justify-center mx-auto mb-4 text-red-400">
          <AlertCircle className="w-7 h-7" />
        </div>
        <h2 className="text-xl font-bold text-[#F8FAFC] mb-2">Link Inválido ou Expirado</h2>
        <p className="text-sm text-[#94A3B8] mb-6 leading-relaxed">
          {errorMessage}
        </p>
        <button
          onClick={() => router.push("/")}
          className="w-full py-3 px-4 bg-[#162032] hover:bg-[#1E293B] border border-[#334155] rounded-xl text-sm font-semibold text-[#F8FAFC] transition-colors"
        >
          Voltar para a Página Inicial
        </button>
      </div>
    );
  }

  return (
    <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-8 sm:p-10 max-w-lg w-full mx-auto shadow-2xl relative overflow-hidden">
      <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-[#C5A059] to-transparent" />

      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-12 h-12 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-[#C5A059] mb-4">
          <ShieldCheck className="w-6 h-6" />
        </div>
        <span className="block text-xs uppercase tracking-widest text-[#C5A059] font-medium mb-1">
          Acesso Confirmado
        </span>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#F8FAFC] tracking-tight">
          Olá, {userName ? userName.split(" ")[0] : "Estrategista"}!
        </h1>
        <p className="text-sm text-[#94A3B8] mt-2">
          Crie sua senha pessoal para ativar sua conta no <strong className="text-white">Marco Zero</strong>.
        </p>
        {userEmail && (
          <p className="text-xs text-[#64748B] mt-1 font-mono">{userEmail}</p>
        )}
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div>
          <label className="block text-xs font-medium text-[#CBD5E1] uppercase tracking-wider mb-2">
            Nova Senha
          </label>
          <div className="relative">
            <input
              type={showPassword ? "text" : "password"}
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Mínimo de 8 caracteres"
              className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none focus:ring-1 focus:ring-[#C5A059] transition-all pr-10"
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-[#64748B] hover:text-[#CBD5E1]"
            >
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-[#CBD5E1] uppercase tracking-wider mb-2">
            Confirmar Senha
          </label>
          <input
            type={showPassword ? "text" : "password"}
            required
            minLength={8}
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder="Digite a mesma senha novamente"
            className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none focus:ring-1 focus:ring-[#C5A059] transition-all"
          />
        </div>

        {submitError && (
          <div className="flex items-center gap-2 text-xs text-red-400 bg-red-500/10 border border-red-500/20 p-3 rounded-xl">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{submitError}</span>
          </div>
        )}

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-4 px-6 bg-gradient-to-r from-[#C5A059] to-[#E5C378] hover:from-[#B8934B] hover:to-[#D4B267] text-[#050811] font-bold text-sm rounded-xl transition-all shadow-lg shadow-[#C5A059]/20 flex items-center justify-center gap-2 group disabled:opacity-50"
        >
          {submitting ? (
            <div className="w-5 h-5 border-2 border-[#050811]/30 border-t-[#050811] rounded-full animate-spin" />
          ) : (
            <>
              <span>Ativar Conta e Entrar</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </>
          )}
        </button>

        <p className="text-center text-xs text-[#64748B] pt-2">
          Suas credenciais são criptografadas com padrão militar (Argon2 / SHA-256).
        </p>
      </form>
    </div>
  );
}

export default function AtivarPage() {
  return (
    <div className="min-h-screen bg-[#050811] text-[#E2E8F0] flex flex-col items-center justify-center p-4">
      <Suspense
        fallback={
          <div className="flex flex-col items-center justify-center">
            <div className="w-10 h-10 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin mb-4" />
            <p className="text-sm text-[#9CA3AF]">Carregando...</p>
          </div>
        }
      >
        <ActivationForm />
      </Suspense>
    </div>
  );
}
