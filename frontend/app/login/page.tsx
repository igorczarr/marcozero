"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useAuth, useClerk } from "@clerk/nextjs";
import { useSignIn, useSignUp } from "@clerk/nextjs/legacy";
import {
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  Sun,
  Moon,
  KeyRound,
  RotateCw,
  Copy,
  Check,
  User,
} from "lucide-react";
import { motion, AnimatePresence, Variants } from "framer-motion";

// =========================================================================
// 1. SÍMBOLO OFICIAL VRTICE (ARQUITETURA VETORIAL MARCO ZERO)
// =========================================================================
const symbolPathVariants: Variants = {
  hidden: { pathLength: 0, strokeOpacity: 0 },
  visible: {
    pathLength: 1,
    strokeOpacity: 1,
    transition: {
      pathLength: { duration: 1.6, ease: "easeInOut" },
      strokeOpacity: { duration: 0.3, ease: "easeOut" },
    },
  },
};

const MarcoZeroSymbol = ({
  className = "",
  color = "#C7A96F",
}: {
  className?: string;
  color?: string;
}) => (
  <svg
    version="1.1"
    xmlns="http://www.w3.org/2000/svg"
    viewBox="340 360 380 380"
    xmlSpace="preserve"
    className={`overflow-visible ${className}`}
  >
    <g fill="none">
      <motion.path
        variants={symbolPathVariants}
        initial="hidden"
        animate="visible"
        stroke={color}
        strokeWidth="14"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="drop-shadow-[0_0_12px_rgba(199,169,111,0.45)]"
        d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
      />
      <motion.polygon
        variants={symbolPathVariants}
        initial="hidden"
        animate="visible"
        stroke={color}
        strokeWidth="14"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="drop-shadow-[0_0_12px_rgba(199,169,111,0.45)]"
        points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
      />
    </g>
  </svg>
);

export default function MarcoZeroLoginPage() {
  const router = useRouter();
  const { isLoaded: isClerkAuthLoaded, isSignedIn: isClerkSignedIn, getToken: getClerkToken } = useAuth();
  const clerk = useClerk();
  const { isLoaded: isSignInLoaded, signIn: clerkSignIn, setActive: setActiveSignIn } = useSignIn();
  const { isLoaded: isSignUpLoaded, signUp: clerkSignUp, setActive: setActiveSignUp } = useSignUp();
  const hasAutoExchangedRef = useRef(false);
  const emailCheckTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const emailCheckAbortRef = useRef<AbortController | null>(null);

  // === STATE MACHINE: PRELOADER OFICIAL COM ANIMAÇÃO DA LOGO ===
  const [appState, setAppState] = useState<"preloading" | "auth">("preloading");
  const [preloadIndex, setPreloadIndex] = useState(0);

  // === MODO DE VISUALIZAÇÃO: LOGIN | CADASTRO CLERK | VERIFICAÇÃO CLERK | RECUPERAÇÃO ===
  const [viewMode, setViewMode] = useState<
    "login" | "clerk_signup" | "clerk_verify_signup" | "clerk_verify_signin" | "forgot_request" | "forgot_confirm"
  >("login");

  // === TEMA DUAL: SOVEREIGN (LIGHT PADRÃO) / LEGACY (DARK) ===
  const [theme, setTheme] = useState<"sovereign" | "legacy">("sovereign");

  // === FORMULÁRIO E CREDENCIAIS ===
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [clerkVerifyCode, setClerkVerifyCode] = useState("");
  const [isClerkOAuthLoading, setIsClerkOAuthLoading] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [authSuccess, setAuthSuccess] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [successBanner, setSuccessBanner] = useState("");
  const [shake, setShake] = useState(false);

  // === DETECÇÃO DINÂMICA: STAFF (ADMIN, GESTOR, COLABORADOR) -> CÓDIGO DE ACESSO ===
  const [authMode, setAuthMode] = useState<"password" | "access_code">("password");
  const [detectedRoleLabel, setDetectedRoleLabel] = useState<string | null>(null);
  const [accessCode, setAccessCode] = useState("");

  // === GOOGLE AUTHENTICATOR (TOTP) ===
  const [requires2FA, setRequires2FA] = useState(false);
  const [twoFactorCode, setTwoFactorCode] = useState("");
  const [twoFactorMessage, setTwoFactorMessage] = useState("");
  const [isVerifying2FA, setIsVerifying2FA] = useState(false);

  // === SETUP INICIAL GOOGLE AUTHENTICATOR (ADMIN, GESTOR, COLABORADOR) ===
  const [totpSetupData, setTotpSetupData] = useState<{
    qrCode: string;
    secret: string;
    role: string;
    message: string;
  } | null>(null);
  const [copiedSecret, setCopiedSecret] = useState(false);

  // === REDEFINIÇÃO DE SENHA ===
  const [resetCode, setResetCode] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showNewPassword, setShowNewPassword] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  // 1. Inicializa o tema do localStorage, limpa tokens antigos e detecta callback do Clerk
  useEffect(() => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("orion_token");
      sessionStorage.removeItem("orion_token");

      const params = new URLSearchParams(window.location.search);
      if (params.get("clerk_sync") === "1" || params.get("logged_out") === "1") {
        setAppState("auth");
      }

      try {
        const savedTheme = localStorage.getItem("marco_zero_theme_v1") as
          | "sovereign"
          | "legacy"
          | null;
        if (savedTheme === "sovereign" || savedTheme === "legacy") {
          setTheme(savedTheme);
          document.documentElement.setAttribute("data-theme", savedTheme);
        } else {
          setTheme("sovereign");
          document.documentElement.setAttribute("data-theme", "sovereign");
        }
      } catch {
        setTheme("sovereign");
        document.documentElement.setAttribute("data-theme", "sovereign");
      }
    }
  }, []);

  // 1B. Troca o token da sessão Clerk por um JWT interno Marco Zero
  const exchangeClerkSession = useCallback(
    async (explicitToken?: string | null) => {
      setIsVerifying(true);
      setErrorMessage("");
      try {
        let clerkToken = explicitToken || (await getClerkToken());
        if (!clerkToken) {
          // Pequeno retry caso a sessão ativa do Clerk esteja finalizando propagação
          await new Promise((r) => setTimeout(r, 350));
          clerkToken = await getClerkToken();
        }
        if (!clerkToken) {
          throw new Error("Não foi possível obter a sessão do Clerk. Tente novamente.");
        }

        const res = await fetch(`${API_URL}/api/auth/clerk-exchange`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ clerk_token: clerkToken }),
        });

        const data = await res.json().catch(() => ({}));

        if (res.status === 403 || data?.action === "require_totp") {
          // Admin tentou entrar pelo Clerk -> encerra sessão Clerk e direciona ao Google Authenticator
          await clerk.signOut().catch(() => {});
          if (data?.email) {
            setEmail((prev) => (prev.trim() ? prev : String(data.email)));
          }
          setAuthMode("access_code");
          setDetectedRoleLabel("Administrador");
          setErrorMessage("");
          setSuccessBanner(
            data?.detail ||
              "Contas de Administrador acessam exclusivamente pelo Google Authenticator. Digite seu e-mail e o código de 6 dígitos."
          );
          setIsVerifying(false);
          setIsClerkOAuthLoading(false);
          return;
        }

        if (!res.ok) {
          throw new Error(data?.detail || "Falha ao sincronizar sua conta com o Marco Zero.");
        }

        if (!data?.access_token) {
          throw new Error(data?.detail || "Sessão não autorizada para acesso direto.");
        }

        sessionStorage.setItem("orion_token", data.access_token);
        localStorage.setItem("orion_token", data.access_token);
        if (data.user) {
          localStorage.setItem("marco_zero_current_user", JSON.stringify(data.user));
        }

        setSuccessBanner(
          data.matched_paid_purchase
            ? "Plano ativo identificado automaticamente! Abrindo painel..."
            : "Acesso liberado com 7 dias gratuitos! Abrindo painel..."
        );
        setAuthSuccess(true);
        setTimeout(() => {
          router.push("/dashboard");
        }, 850);
      } catch (err: any) {
        await clerk.signOut().catch(() => {});
        if (typeof window !== "undefined" && window.location.search.includes("clerk_sync=")) {
          window.history.replaceState({}, "", "/login");
        }
        setErrorMessage(err?.message || "Erro ao validar sua sessão Clerk.");
        setIsVerifying(false);
        setIsClerkOAuthLoading(false);
        setShake(true);
        setTimeout(() => setShake(false), 400);
      }
    },
    [API_URL, clerk, getClerkToken, router]
  );

  // 1C. Auto-sincronização quando o cliente volta do OAuth/Clerk (?clerk_sync=1 ou sessão Clerk ativa)
  useEffect(() => {
    if (
      !isClerkAuthLoaded ||
      !isClerkSignedIn ||
      authSuccess ||
      authMode === "access_code" ||
      hasAutoExchangedRef.current
    ) {
      return;
    }
    if (typeof window !== "undefined") {
      if (localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")) {
        return;
      }
      const params = new URLSearchParams(window.location.search);
      if (params.get("logged_out") === "1") {
        // Garante encerramento limpo da sessão Clerk após logout explícito
        clerk.signOut().catch(() => {});
        return;
      }
      if (params.get("clerk_sync") === "1") {
        window.history.replaceState({}, "", "/login");
      }
    }
    hasAutoExchangedRef.current = true;
    setAppState("auth");
    exchangeClerkSession();
  }, [isClerkAuthLoaded, isClerkSignedIn, authSuccess, authMode, clerk, exchangeClerkSession]);

  const toggleTheme = () => {
    const nextTheme = theme === "sovereign" ? "legacy" : "sovereign";
    setTheme(nextTheme);
    try {
      localStorage.setItem("marco_zero_theme_v1", nextTheme);
    } catch {}
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", nextTheme);
    }
  };

  // 2. Preloader fluido (~1.8s)
  const preloadMessages = [
    "Preparando seu painel...",
    "Carregando seus estudos e conteúdos...",
    "Abrindo o Marco Zero...",
  ];

  useEffect(() => {
    if (appState !== "preloading") return;

    const t1 = setTimeout(() => setPreloadIndex(1), 550);
    const t2 = setTimeout(() => setPreloadIndex(2), 1150);
    const tEnd = setTimeout(() => setAppState("auth"), 1800);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(tEnd);
    };
  }, [appState]);

  const handleSkipPreloader = () => {
    setAppState("auth");
  };

  useEffect(() => {
    return () => {
      if (emailCheckTimerRef.current) clearTimeout(emailCheckTimerRef.current);
      emailCheckAbortRef.current?.abort();
    };
  }, []);

  // 3. Verificação dinâmica de e-mail (detecta Admin, Gestor, Colaborador)
  const checkEmailProfile = async (targetEmail: string) => {
    if (emailCheckTimerRef.current) {
      clearTimeout(emailCheckTimerRef.current);
      emailCheckTimerRef.current = null;
    }
    const clean = targetEmail.trim().toLowerCase();
    if (!clean || !clean.includes("@") || !clean.includes(".")) {
      emailCheckAbortRef.current?.abort();
      setAuthMode("password");
      setDetectedRoleLabel(null);
      return;
    }

    emailCheckAbortRef.current?.abort();
    const controller = new AbortController();
    emailCheckAbortRef.current = controller;

    try {
      const res = await fetch(`${API_URL}/api/auth/check-email`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: clean }),
        signal: controller.signal,
      });
      if (res.ok) {
        const data = await res.json();
        if (data.auth_mode === "access_code") {
          setAuthMode("access_code");
          setDetectedRoleLabel(data.role_label || "Corporativo");
        } else {
          setAuthMode("password");
          setDetectedRoleLabel(null);
        }
      }
    } catch {
      // Ignora AbortError ou falha transitória de rede
    }
  };

  const handleEmailChange = (newVal: string) => {
    setEmail(newVal);
    setErrorMessage("");
    setSuccessBanner("");

    if (emailCheckTimerRef.current) {
      clearTimeout(emailCheckTimerRef.current);
      emailCheckTimerRef.current = null;
    }

    const clean = newVal.trim().toLowerCase();
    // Heurística imediata para rápida transição de UI
    const isStaffHint =
      clean.includes("admin") ||
      clean.includes("gestor") ||
      clean.includes("colab") ||
      clean.includes("gerente") ||
      clean.includes("analyst");

    if (isStaffHint && authMode !== "access_code") {
      setAuthMode("access_code");
      setDetectedRoleLabel("Corporativo");
    }

    if (clean.includes("@") && clean.includes(".")) {
      emailCheckTimerRef.current = setTimeout(() => {
        checkEmailProfile(clean);
      }, 300);
    }
  };

  // 4. Login Principal (Suporta tanto Código de Acesso do Staff quanto Senha do Cliente)
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage("");
    setSuccessBanner("");

    // FLUXO A: Perfil Corporativo (Admin, Gestor, Colaborador) -> Código de Acesso TOTP
    if (authMode === "access_code") {
      if (!email || !accessCode || accessCode.length !== 6) {
        setErrorMessage("Digite o código de acesso de 6 dígitos gerado no Google Authenticator.");
        setShake(true);
        setTimeout(() => setShake(false), 400);
        return;
      }

      setIsVerifying(true);
      const startedAt = Date.now();
      try {
        const response = await fetch(`${API_URL}/api/auth/login-access-code`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: email.trim(),
            code: accessCode.trim(),
          }),
        });

        if (!response.ok) {
          const elapsedMs = Date.now() - startedAt;
          const errData = await response.json().catch(() => null);
          if (response.status === 401 && elapsedMs > 15000) {
            throw new Error(
              "O servidor estava iniciando e o código de 30s expirou no trajeto. Digite o código atual do Google Authenticator."
            );
          }
          throw new Error(errData?.detail || "Código de acesso incorreto ou expirado.");
        }

        const data = await response.json();

        // Se o staff ainda não ativou o Google Authenticator
        if (data.requires_totp_setup) {
          setTotpSetupData({
            qrCode: data.qr_code_base64,
            secret: data.totp_secret,
            role: data.role || "admin",
            message: data.message || "Escaneie o QR Code no seu aplicativo Google Authenticator.",
          });
          setIsVerifying(false);
          return;
        }

        // Sucesso no login corporativo
        setAuthSuccess(true);
        sessionStorage.setItem("orion_token", data.access_token);
        localStorage.setItem("orion_token", data.access_token);

        setTimeout(() => {
          router.push("/dashboard");
        }, 900);
      } catch (err: any) {
        setErrorMessage(err.message || "Não foi possível validar o código de acesso.");
        setAccessCode("");
        setIsVerifying(false);
        setShake(true);
        setTimeout(() => setShake(false), 400);
      }
      return;
    }

    // FLUXO B: Cliente -> Autenticação via Clerk (com fallback gracioso para contas legadas pré-Clerk)
    if (!email || !password) return;

    const cleanEmail = email.trim().toLowerCase();
    setIsVerifying(true);
    setTotpSetupData(null);
    setRequires2FA(false);

    try {
      // Verifica antes se o e-mail é Admin/Staff (garante Google Authenticator exclusivo)
      try {
        const chk = await fetch(`${API_URL}/api/auth/check-email`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: cleanEmail }),
        });
        if (chk.ok) {
          const chkData = await chk.json();
          if (chkData?.auth_mode === "access_code") {
            setAuthMode("access_code");
            setDetectedRoleLabel(chkData.role_label || "Administrador");
            setPassword("");
            setIsVerifying(false);
            setErrorMessage(
              "Conta de Administrador detectada. Digite o código de 6 dígitos do Google Authenticator."
            );
            return;
          }
        }
      } catch {
        // segue fluxo normal
      }

      // 1) Tenta autenticar via Clerk primeiro (método padrão para clientes)
      let shouldFallbackLegacy = false;
      if (isSignInLoaded && clerkSignIn && setActiveSignIn) {
        try {
          const attempt = await clerkSignIn.create({
            identifier: cleanEmail,
            password,
          });

          if (attempt.status === "complete" && attempt.createdSessionId) {
            hasAutoExchangedRef.current = true;
            await setActiveSignIn({ session: attempt.createdSessionId });
            await exchangeClerkSession();
            return;
          }

          if (attempt.status === "needs_second_factor") {
            const emailSecondFactor = attempt.supportedSecondFactors?.find(
              (f: any) => f.strategy === "email_code"
            );
            if (emailSecondFactor) {
              await clerkSignIn.prepareSecondFactor({ strategy: "email_code" } as any);
              setViewMode("clerk_verify_signin");
              setSuccessBanner("Enviamos um código de segurança para o seu e-mail.");
              setIsVerifying(false);
              return;
            }
          }

          if (attempt.status === "needs_first_factor") {
            const emailFactor: any = attempt.supportedFirstFactors?.find(
              (f: any) => f.strategy === "email_code"
            );
            if (emailFactor?.emailAddressId) {
              await clerkSignIn.prepareFirstFactor({
                strategy: "email_code",
                emailAddressId: emailFactor.emailAddressId,
              });
              setViewMode("clerk_verify_signin");
              setSuccessBanner("Enviamos um código de 6 dígitos para o seu e-mail.");
              setIsVerifying(false);
              return;
            }
          }
        } catch (clerkErr: any) {
          const errCode = clerkErr?.errors?.[0]?.code || "";
          const errMsg = clerkErr?.errors?.[0]?.longMessage || clerkErr?.errors?.[0]?.message || "";
          if (
            errCode === "form_identifier_not_found" ||
            errCode === "strategy_for_user_invalid" ||
            errCode === "form_password_not_set"
          ) {
            // Cliente legado cadastrado antes da adoção do Clerk -> tenta fallback interno
            shouldFallbackLegacy = true;
          } else if (errCode === "session_exists") {
            hasAutoExchangedRef.current = true;
            await exchangeClerkSession();
            return;
          } else {
            throw new Error(
              errCode === "form_password_incorrect"
                ? "Senha incorreta. Tente novamente ou entre com Google."
                : errMsg || "Não foi possível autenticar via Clerk. Verifique seu e-mail e senha."
            );
          }
        }
      } else {
        shouldFallbackLegacy = true;
      }

      if (!shouldFallbackLegacy) {
        setIsVerifying(false);
        return;
      }

      // 2) Fallback para contas legadas ainda não migradas ao Clerk
      const formData = new URLSearchParams();
      formData.append("username", cleanEmail);
      formData.append("password", password);

      const response = await fetch(`${API_URL}/api/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData.toString(),
      });

      if (!response.ok) {
        throw new Error(
          "Conta não encontrada ou senha incorreta. Se é sua primeira vez, clique em 'Criar conta gratuita' abaixo ou entre com Google."
        );
      }

      const data = await response.json();

      if (data.requires_totp_setup) {
        setTotpSetupData({
          qrCode: data.qr_code_base64,
          secret: data.totp_secret,
          role: data.role || "admin",
          message:
            data.message ||
            "Escaneie o QR Code no seu aplicativo Google Authenticator.",
        });
        setIsVerifying(false);
        return;
      }

      if (data.requires_2fa) {
        setRequires2FA(true);
        if (data.message) setTwoFactorMessage(data.message);
        setIsVerifying(false);
        return;
      }

      setAuthSuccess(true);
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 900);
    } catch (err: any) {
      setErrorMessage(
        err.message || "Não foi possível autenticar. Verifique sua conexão."
      );
      setPassword("");
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 4B. Login de Cliente via Google (Clerk OAuth)
  const handleClerkGoogleLogin = async () => {
    setErrorMessage("");
    setSuccessBanner("");
    if (!isSignInLoaded || !clerkSignIn) {
      setErrorMessage("Aguarde um instante enquanto inicializamos a autenticação segura...");
      return;
    }
    setIsClerkOAuthLoading(true);
    try {
      if (isClerkSignedIn) {
        await clerk.signOut().catch(() => {});
      }
      await clerkSignIn.authenticateWithRedirect({
        strategy: "oauth_google",
        redirectUrl: "/login/sso-callback",
        redirectUrlComplete: "/login?clerk_sync=1",
      });
    } catch (err: any) {
      const msg =
        err?.errors?.[0]?.longMessage ||
        err?.errors?.[0]?.message ||
        "Não foi possível iniciar o login com Google pelo Clerk.";
      setErrorMessage(msg);
      setIsClerkOAuthLoading(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 4C. Cadastro de Novo Cliente via Clerk (preservando a mesma tela)
  const handleClerkSignUp = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage("");
    setSuccessBanner("");

    if (!isSignUpLoaded || !clerkSignUp || !setActiveSignUp) {
      setErrorMessage("Aguarde o carregamento do módulo de cadastro...");
      return;
    }

    const cleanEmail = email.trim().toLowerCase();
    if (!cleanEmail || !password || password.length < 8) {
      setErrorMessage("Informe seu e-mail e uma senha de no mínimo 8 caracteres.");
      setShake(true);
      setTimeout(() => setShake(false), 400);
      return;
    }

    setIsVerifying(true);
    try {
      const nameParts = fullName.trim().split(/\s+/).filter(Boolean);
      const firstName = nameParts[0] || undefined;
      const lastName = nameParts.length > 1 ? nameParts.slice(1).join(" ") : undefined;

      const result = await clerkSignUp.create({
        emailAddress: cleanEmail,
        password,
        ...(firstName ? { firstName } : {}),
        ...(lastName ? { lastName } : {}),
      });

      if (result.status === "complete" && result.createdSessionId) {
        hasAutoExchangedRef.current = true;
        await setActiveSignUp({ session: result.createdSessionId });
        await exchangeClerkSession();
        return;
      }

      await clerkSignUp.prepareEmailAddressVerification({ strategy: "email_code" });
      setClerkVerifyCode("");
      setViewMode("clerk_verify_signup");
      setSuccessBanner(`Enviamos um código de 6 dígitos para ${cleanEmail}.`);
      setIsVerifying(false);
    } catch (err: any) {
      const code = err?.errors?.[0]?.code || "";
      const msg =
        code === "form_identifier_exists"
          ? "Este e-mail já possui conta. Volte ao login ou clique em 'Continuar com Google'."
          : code === "form_password_pwned"
          ? "Escolha uma senha mais forte (evite senhas muito comuns)."
          : err?.errors?.[0]?.longMessage ||
            err?.errors?.[0]?.message ||
            "Não foi possível concluir o cadastro.";
      setErrorMessage(msg);
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 4D. Verificação de Código de E-mail (Cadastro Clerk)
  const handleClerkVerifySignUp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isSignUpLoaded || !clerkSignUp || !setActiveSignUp || clerkVerifyCode.length !== 6) return;

    setIsVerifying(true);
    setErrorMessage("");
    try {
      const result = await clerkSignUp.attemptEmailAddressVerification({
        code: clerkVerifyCode.trim(),
      });
      if (result.status === "complete" && result.createdSessionId) {
        hasAutoExchangedRef.current = true;
        await setActiveSignUp({ session: result.createdSessionId });
        await exchangeClerkSession();
        return;
      }
      throw new Error("Verificação incompleta. Solicite um novo código.");
    } catch (err: any) {
      setErrorMessage(
        err?.errors?.[0]?.longMessage ||
          err?.errors?.[0]?.message ||
          err?.message ||
          "Código inválido ou expirado."
      );
      setClerkVerifyCode("");
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 4E. Verificação de Código de E-mail (Login Clerk)
  const handleClerkVerifySignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isSignInLoaded || !clerkSignIn || !setActiveSignIn || clerkVerifyCode.length !== 6) return;

    setIsVerifying(true);
    setErrorMessage("");
    try {
      let attempt: any;
      if (clerkSignIn.status === "needs_second_factor") {
        attempt = await clerkSignIn.attemptSecondFactor({
          strategy: "email_code",
          code: clerkVerifyCode.trim(),
        } as any);
      } else {
        attempt = await clerkSignIn.attemptFirstFactor({
          strategy: "email_code",
          code: clerkVerifyCode.trim(),
        });
      }
      if (attempt.status === "complete" && attempt.createdSessionId) {
        hasAutoExchangedRef.current = true;
        await setActiveSignIn({ session: attempt.createdSessionId });
        await exchangeClerkSession();
        return;
      }
      throw new Error("Código não confirmado. Tente novamente.");
    } catch (err: any) {
      setErrorMessage(
        err?.errors?.[0]?.longMessage ||
          err?.errors?.[0]?.message ||
          err?.message ||
          "Código inválido ou expirado."
      );
      setClerkVerifyCode("");
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 5. Verificação de 2FA em modal dedicado (se necessário)
  const handleVerify2FA = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!twoFactorCode || twoFactorCode.length !== 6) return;

    setIsVerifying2FA(true);
    setErrorMessage("");

    try {
      const response = await fetch(`${API_URL}/api/auth/verify-2fa`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email,
          password,
          code: twoFactorCode,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        throw new Error(
          errorData?.detail || "Código do Google Authenticator incorreto ou expirado."
        );
      }

      const data = await response.json();

      setAuthSuccess(true);
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 900);
    } catch (err: any) {
      setErrorMessage(err.message || "Falha na verificação do código.");
      setTwoFactorCode("");
      setIsVerifying2FA(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 6. Setup Inicial e Ativação do Google Authenticator
  const handleVerifySetupTOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!twoFactorCode || twoFactorCode.length !== 6) return;

    setIsVerifying2FA(true);
    setErrorMessage("");

    try {
      const response = await fetch(`${API_URL}/api/auth/totp/setup-and-verify`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email,
          password: password || "SetupDirect",
          code: twoFactorCode,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        throw new Error(
          errorData?.detail ||
            "Código incorreto. Verifique o horário do celular e tente novamente."
        );
      }

      const data = await response.json();

      setAuthSuccess(true);
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 900);
    } catch (err: any) {
      setErrorMessage(err.message || "Erro ao validar o Google Authenticator.");
      setTwoFactorCode("");
      setIsVerifying2FA(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 7. Fluxo de Redefinição de Senha: Solicitar Código
  const handleRequestPasswordReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) {
      setErrorMessage("Informe seu e-mail para receber o código de recuperação.");
      setShake(true);
      setTimeout(() => setShake(false), 400);
      return;
    }

    setIsVerifying(true);
    setErrorMessage("");
    setSuccessBanner("");

    try {
      const res = await fetch(`${API_URL}/api/auth/forgot-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email.trim() }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data?.detail || "Não foi possível enviar o código.");
      }

      if (data.preview_code) {
        setResetCode(data.preview_code);
      }

      setSuccessBanner(data.message || "Código de recuperação gerado!");
      setViewMode("forgot_confirm");
      setIsVerifying(false);
    } catch (err: any) {
      setErrorMessage(err.message || "Erro ao solicitar recuperação.");
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  // 8. Fluxo de Redefinição de Senha: Confirmar Nova Senha
  const handleConfirmPasswordReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage("");
    setSuccessBanner("");

    if (!resetCode || resetCode.length !== 6) {
      setErrorMessage("Digite o código de 6 dígitos recebido.");
      setShake(true);
      setTimeout(() => setShake(false), 400);
      return;
    }
    if (!newPassword || newPassword.length < 6) {
      setErrorMessage("A nova senha deve ter no mínimo 6 caracteres.");
      setShake(true);
      setTimeout(() => setShake(false), 400);
      return;
    }
    if (newPassword !== confirmPassword) {
      setErrorMessage("A confirmação da senha não coincide com a nova senha.");
      setShake(true);
      setTimeout(() => setShake(false), 400);
      return;
    }

    setIsVerifying(true);

    try {
      const res = await fetch(`${API_URL}/api/auth/reset-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: email.trim(),
          code: resetCode.trim(),
          new_password: newPassword,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data?.detail || "Falha ao redefinir a senha.");
      }

      setSuccessBanner("Senha redefinida com sucesso! Conectando...");
      setAuthSuccess(true);
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 950);
    } catch (err: any) {
      setErrorMessage(err.message || "Erro ao atualizar a senha.");
      setIsVerifying(false);
      setShake(true);
      setTimeout(() => setShake(false), 400);
    }
  };

  const handleCopySecret = () => {
    if (!totpSetupData?.secret) return;
    navigator.clipboard.writeText(totpSetupData.secret);
    setCopiedSecret(true);
    setTimeout(() => setCopiedSecret(false), 2000);
  };

  const isSovereign = theme === "sovereign";

  return (
    <div
      className={`min-h-screen w-screen overflow-y-auto overflow-x-hidden flex flex-col justify-between items-center p-4 sm:p-6 relative font-montserrat select-none transition-colors duration-700 ${
        isSovereign
          ? "bg-[#F3EFE6] text-[#261810] selection:bg-[#C7A96F] selection:text-[#261810]"
          : "bg-[#04060A] text-[#F5F2EB] selection:bg-[#D4AF37] selection:text-[#04060A]"
      }`}
    >
      {/* =====================================================================
          FUNDO IMPONENTE, CONTRASTANTE E DINÂMICO
          ===================================================================== */}
      {/* 1. Base Dramática de Gradiente */}
      <div
        className={`absolute inset-0 pointer-events-none transition-opacity duration-700 ${
          isSovereign
            ? "bg-gradient-to-b from-[#FAF8F4] via-[#F3EFE6] to-[#E8E1D3]"
            : "bg-[radial-gradient(ellipse_120%_90%_at_50%_-10%,_#0B1323_0%,_#04060A_65%,_#020305_100%)]"
        }`}
      />

      {/* 2. Orbe Superior Dinâmico (Pulsação Dourada Suave) */}
      <motion.div
        animate={{
          x: [-35, 35, -20, 0],
          y: [-25, 20, -15, 0],
          scale: [1, 1.15, 0.95, 1],
          opacity: isSovereign ? [0.18, 0.32, 0.18] : [0.28, 0.48, 0.28],
        }}
        transition={{
          duration: 14,
          repeat: Infinity,
          ease: "easeInOut",
        }}
        className={`absolute -top-36 left-1/2 -translate-x-1/2 w-[680px] h-[680px] rounded-full blur-[140px] pointer-events-none ${
          isSovereign ? "bg-[#C7A96F]" : "bg-[#D4AF37]"
        }`}
      />

      {/* 3. Orbe Inferior Contrastante (Azul Profundo Meia-Noite) */}
      <motion.div
        animate={{
          x: [40, -40, 25, 0],
          y: [20, -25, 10, 0],
          scale: [0.95, 1.12, 1, 0.95],
          opacity: isSovereign ? [0.06, 0.14, 0.06] : [0.35, 0.55, 0.35],
        }}
        transition={{
          duration: 18,
          repeat: Infinity,
          ease: "easeInOut",
        }}
        className={`absolute -bottom-48 left-1/3 w-[620px] h-[620px] rounded-full blur-[150px] pointer-events-none ${
          isSovereign ? "bg-[#3E2B1E]" : "bg-[#101D33]"
        }`}
      />

      {/* 4. Anel Orbital de Precisão Astronômica */}
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 110, repeat: Infinity, ease: "linear" }}
        className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[760px] h-[760px] rounded-full border border-[var(--mz-gold)]/15 pointer-events-none [mask-image:radial-gradient(ellipse_at_center,transparent_45%,black_100%)]"
      >
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full bg-[var(--mz-gold)] shadow-[0_0_10px_var(--mz-gold)]" />
      </motion.div>

      {/* 5. Malha Arquitetônica com Foco Central */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(199,169,111,0.035)_1px,transparent_1px),linear-gradient(90deg,rgba(199,169,111,0.035)_1px,transparent_1px)] bg-[size:44px_44px] pointer-events-none [mask-image:radial-gradient(ellipse_at_center,black_35%,transparent_75%)]" />

      {/* =====================================================================
          PRELOADER FLUIDO MARCO ZERO
          ===================================================================== */}
      <AnimatePresence mode="wait">
        {appState === "preloading" && (
          <motion.div
            key="preloader"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0, scale: 0.98, filter: "blur(6px)" }}
            transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
            className={`fixed inset-0 z-50 flex flex-col items-center justify-center p-6 ${
              isSovereign ? "bg-[#F3EFE6]" : "bg-[#04060A]"
            }`}
          >
            <div className="relative z-10 flex flex-col items-center max-w-sm w-full text-center">
              <div className="w-16 h-16 mb-5 relative">
                <MarcoZeroSymbol color={isSovereign ? "#8A6832" : "#D4AF37"} />
              </div>

              <div className="mb-6">
                <h1 className="font-abhaya text-3xl font-bold tracking-tight lowercase">
                  marco zero.
                </h1>
                <p className="text-[10px] font-bold uppercase tracking-[0.24em] text-[var(--mz-gold-text)] mt-1">
                  Ordem gera progresso.
                </p>
              </div>

              <div className="h-8 flex items-center justify-center mb-5 px-4">
                <AnimatePresence mode="wait">
                  <motion.p
                    key={preloadIndex}
                    initial={{ opacity: 0, y: 4 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -4 }}
                    transition={{ duration: 0.25 }}
                    className="text-xs text-[var(--mz-muted)] font-medium"
                  >
                    {preloadMessages[preloadIndex]}
                  </motion.p>
                </AnimatePresence>
              </div>

              <div className="w-48 h-[1.5px] bg-[var(--mz-rule)] rounded-full overflow-hidden relative mb-5">
                <motion.div
                  initial={{ width: "0%" }}
                  animate={{ width: "100%" }}
                  transition={{ duration: 1.8, ease: "easeInOut" }}
                  className="absolute left-0 top-0 h-full bg-[var(--mz-gold)] shadow-[0_0_8px_var(--mz-gold)]"
                />
              </div>

              <button
                type="button"
                onClick={handleSkipPreloader}
                className="text-[11px] font-medium text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
              >
                Entrar &rarr;
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* =====================================================================
          TOPO: SELETOR DISCRETO DE TEMA
          ===================================================================== */}
      <header className="w-full max-w-5xl flex items-center justify-end z-20">
        <button
          type="button"
          onClick={toggleTheme}
          className="p-2 rounded-xl bg-[var(--mz-subtle)]/70 hover:bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors flex items-center gap-1.5 text-xs font-semibold cursor-pointer shadow-xs backdrop-blur-md"
          title={`Alternar para modo ${isSovereign ? "escuro" : "claro"}`}
        >
          {isSovereign ? (
            <Moon className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
          ) : (
            <Sun className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
          )}
          <span className="text-[10px] uppercase tracking-wider font-bold">
            {isSovereign ? "Escuro" : "Claro"}
          </span>
        </button>
      </header>

      {/* =====================================================================
          CENTRO: CAIXA DE LOGIN MONOLÍTICA COM LOGO EMBUTIDO (SEM SCROLL)
          ===================================================================== */}
      <main className="my-auto w-full max-w-[420px] z-20">
        <motion.div
          animate={shake ? { x: [-6, 6, -5, 5, 0] } : {}}
          transition={{ duration: 0.35 }}
          className="w-full p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)]/90 border border-[var(--mz-gold)]/30 shadow-[0_24px_64px_-16px_rgba(0,0,0,0.65),0_0_40px_rgba(199,169,111,0.08)] backdrop-blur-2xl relative overflow-hidden"
        >
          {/* Filete Especular de Luz Superior no Card */}
          <div className="absolute inset-x-0 top-0 h-[1.5px] bg-gradient-to-r from-transparent via-[var(--mz-gold)]/60 to-transparent pointer-events-none" />

          {/* =================================================================
              CABEÇALHO EMBUTIDO DENTRO DA CAIXA: LOGO + NOME + SLOGAN
              ================================================================= */}
          <div className="flex flex-col items-center text-center pb-4 mb-4 border-b border-[var(--mz-rule)]">
            <div className="w-10 h-10 mb-2 relative">
              <MarcoZeroSymbol color={isSovereign ? "#8A6832" : "#D4AF37"} />
            </div>
            <h1 className="font-abhaya text-2xl font-bold tracking-tight lowercase block leading-none text-[var(--mz-text)]">
              marco zero.
            </h1>
            <p className="text-[10px] font-bold uppercase tracking-[0.24em] text-[var(--mz-gold-text)] mt-1.5">
              Ordem gera progresso.
            </p>
          </div>

          {/* Alertas de Erro ou Sucesso */}
          <AnimatePresence>
            {errorMessage && (
              <motion.div
                initial={{ opacity: 0, y: -4, height: 0 }}
                animate={{ opacity: 1, y: 0, height: "auto" }}
                exit={{ opacity: 0, y: -4, height: 0 }}
                className="p-2.5 rounded-xl bg-red-500/10 border border-red-500/25 flex items-start gap-2 mb-3.5 text-xs text-red-600 dark:text-red-300"
              >
                <AlertCircle className="w-3.5 h-3.5 text-red-500 shrink-0 mt-0.5" />
                <p className="leading-snug">{errorMessage}</p>
              </motion.div>
            )}

            {successBanner && (
              <motion.div
                initial={{ opacity: 0, y: -4, height: 0 }}
                animate={{ opacity: 1, y: 0, height: "auto" }}
                exit={{ opacity: 0, y: -4, height: 0 }}
                className="p-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/25 flex items-start gap-2 mb-3.5 text-xs text-emerald-600 dark:text-emerald-300"
              >
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0 mt-0.5" />
                <p className="leading-snug">{successBanner}</p>
              </motion.div>
            )}
          </AnimatePresence>

          {/* =================================================================
              ESTADO A: SETUP GOOGLE AUTHENTICATOR (ADMIN, GESTOR, COLABORADOR)
              ================================================================= */}
          {totpSetupData ? (
            <form onSubmit={handleVerifySetupTOTP} className="space-y-3.5">
              <div className="text-center space-y-1 pb-1">
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Configuração de Segurança
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Escaneie o QR Code no seu Google Authenticator
                </p>
              </div>

              {/* QR Code Centralizado */}
              <div className="flex flex-col items-center">
                <div className="p-2 rounded-2xl bg-white border border-[var(--mz-rule)] shadow-sm">
                  <img
                    src={totpSetupData.qrCode}
                    alt="QR Code Google Authenticator"
                    className="w-28 h-28 object-contain"
                  />
                </div>

                <div className="mt-2 flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                  <span className="truncate max-w-[170px]">{totpSetupData.secret}</span>
                  <button
                    type="button"
                    onClick={handleCopySecret}
                    className="p-0.5 text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                    title="Copiar chave"
                  >
                    {copiedSecret ? (
                      <Check className="w-3 h-3 text-emerald-400" />
                    ) : (
                      <Copy className="w-3 h-3" />
                    )}
                  </button>
                </div>
              </div>

              {/* Campo de 6 Dígitos */}
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1 text-center">
                  Código de 6 dígitos gerado
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <KeyRound className="w-4 h-4" />
                  </div>
                  <input
                    type="text"
                    maxLength={6}
                    autoFocus
                    value={twoFactorCode}
                    onChange={(e) =>
                      setTwoFactorCode(e.target.value.replace(/\D/g, ""))
                    }
                    disabled={isVerifying2FA || authSuccess}
                    placeholder="000000"
                    className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center font-mono text-base tracking-[0.45em] text-[var(--mz-text)] placeholder:tracking-[0.45em] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] font-bold disabled:opacity-50"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={isVerifying2FA || authSuccess || twoFactorCode.length !== 6}
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {authSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-white" />
                    <span>Conectado com sucesso!</span>
                  </>
                ) : isVerifying2FA ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Validando...</span>
                  </>
                ) : (
                  <>
                    <span>Ativar & Entrar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setTotpSetupData(null);
                  setTwoFactorCode("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Voltar
              </button>
            </form>
          ) : requires2FA ? (
            /* =================================================================
               ESTADO B: MODAL 2FA RESIDUAL
               ================================================================= */
            <form onSubmit={handleVerify2FA} className="space-y-3.5">
              <div className="text-center space-y-1 pb-1">
                <div className="w-8 h-8 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] flex items-center justify-center mx-auto mb-1.5">
                  <ShieldCheck className="w-4 h-4" />
                </div>
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Google Authenticator
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {twoFactorMessage || "Digite os 6 dígitos gerados no aplicativo"}
                </p>
              </div>

              <div>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <KeyRound className="w-4 h-4" />
                  </div>
                  <input
                    type="text"
                    maxLength={6}
                    autoFocus
                    value={twoFactorCode}
                    onChange={(e) =>
                      setTwoFactorCode(e.target.value.replace(/\D/g, ""))
                    }
                    disabled={isVerifying2FA || authSuccess}
                    placeholder="000000"
                    className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center font-mono text-base tracking-[0.45em] text-[var(--mz-text)] placeholder:tracking-[0.45em] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] font-bold disabled:opacity-50"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={isVerifying2FA || authSuccess || twoFactorCode.length !== 6}
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {authSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-white" />
                    <span>Acesso Autorizado!</span>
                  </>
                ) : isVerifying2FA ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Verificando...</span>
                  </>
                ) : (
                  <>
                    <span>Confirmar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setRequires2FA(false);
                  setTwoFactorCode("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Voltar
              </button>
            </form>
          ) : viewMode === "forgot_request" ? (
            /* =================================================================
               ESTADO C1: REDEFINIÇÃO DE SENHA (ETAPA 1: SOLICITAR CÓDIGO)
               ================================================================= */
            <form onSubmit={handleRequestPasswordReset} className="space-y-3.5">
              <div className="text-center space-y-1 pb-1">
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Redefinição de Senha
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Informe seu e-mail cadastrado para enviarmos o código de recuperação.
                </p>
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  E-mail
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Mail className="w-4 h-4" />
                  </div>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={isVerifying}
                    placeholder="seu.email@empresa.com.br"
                    className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={isVerifying || !email}
                className="w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs mz-btn-primary"
              >
                {isVerifying ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Gerando código...</span>
                  </>
                ) : (
                  <>
                    <span>Enviar Código de Recuperação</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setViewMode("login");
                  setErrorMessage("");
                  setSuccessBanner("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Voltar ao login
              </button>
            </form>
          ) : viewMode === "forgot_confirm" ? (
            /* =================================================================
               ESTADO C2: REDEFINIÇÃO DE SENHA (ETAPA 2: DIGITAR CÓDIGO & NOVA SENHA)
               ================================================================= */
            <form onSubmit={handleConfirmPasswordReset} className="space-y-3">
              <div className="text-center space-y-1 pb-1">
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Cadastrar Nova Senha
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Digite o código de 6 dígitos e sua nova senha de acesso.
                </p>
              </div>

              {/* Código de 6 dígitos */}
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1 text-center">
                  Código de 6 dígitos
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <KeyRound className="w-4 h-4" />
                  </div>
                  <input
                    type="text"
                    maxLength={6}
                    autoFocus
                    value={resetCode}
                    onChange={(e) => setResetCode(e.target.value.replace(/\D/g, ""))}
                    disabled={isVerifying || authSuccess}
                    placeholder="000000"
                    className="w-full pl-9 pr-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center font-mono text-base tracking-[0.45em] text-[var(--mz-text)] placeholder:tracking-[0.45em] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] font-bold disabled:opacity-50"
                  />
                </div>
              </div>

              {/* Nova Senha */}
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  Nova Senha
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Lock className="w-4 h-4" />
                  </div>
                  <input
                    type={showNewPassword ? "text" : "password"}
                    required
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    disabled={isVerifying || authSuccess}
                    placeholder="Mínimo 6 caracteres"
                    className="w-full pl-9 pr-10 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                  <button
                    type="button"
                    onClick={() => setShowNewPassword(!showNewPassword)}
                    className="absolute inset-y-0 right-0 pr-3 flex items-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                    tabIndex={-1}
                  >
                    {showNewPassword ? (
                      <EyeOff className="w-3.5 h-3.5" />
                    ) : (
                      <Eye className="w-3.5 h-3.5" />
                    )}
                  </button>
                </div>
              </div>

              {/* Confirmar Senha */}
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  Confirmar Nova Senha
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Lock className="w-4 h-4" />
                  </div>
                  <input
                    type={showNewPassword ? "text" : "password"}
                    required
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    disabled={isVerifying || authSuccess}
                    placeholder="Repita a nova senha"
                    className="w-full pl-9 pr-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={
                  isVerifying ||
                  authSuccess ||
                  resetCode.length !== 6 ||
                  newPassword.length < 6 ||
                  newPassword !== confirmPassword
                }
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs mt-1 ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {authSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-white" />
                    <span>Senha Redefinida! Conectando...</span>
                  </>
                ) : isVerifying ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Salvando...</span>
                  </>
                ) : (
                  <>
                    <span>Redefinir & Entrar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setViewMode("login");
                  setErrorMessage("");
                  setSuccessBanner("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Voltar ao login
              </button>
            </form>
          ) : viewMode === "clerk_signup" ? (
            /* =================================================================
               ESTADO C3: CADASTRO DE CLIENTE VIA CLERK (MESMO DESIGN MARCO ZERO)
               ================================================================= */
            <form onSubmit={handleClerkSignUp} className="space-y-3">
              <div className="text-center space-y-1 pb-1">
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Criar conta no Marco Zero
                </p>
                <p className="text-[11px] text-[var(--mz-muted)] leading-snug">
                  Use o <strong className="text-[var(--mz-text)]">mesmo e-mail da compra</strong> para liberar seu plano na hora, ou comece com 7 dias grátis.
                </p>
              </div>

              <button
                type="button"
                onClick={handleClerkGoogleLogin}
                disabled={isClerkOAuthLoading || isVerifying || authSuccess}
                className="w-full py-2.5 px-3 rounded-xl bg-[var(--mz-subtle)] hover:bg-[var(--mz-subtle)]/80 border border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50 text-xs font-semibold text-[var(--mz-text)] transition-all flex items-center justify-center gap-2.5 cursor-pointer disabled:opacity-50"
              >
                {isClerkOAuthLoading ? (
                  <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-gold-text)]" />
                ) : (
                  <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
                    <path fill="#4285F4" d="M23.745 12.27c0-.79-.07-1.54-.19-2.27h-11.3v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"/>
                    <path fill="#34A853" d="M12.255 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96h-3.98v3.09C3.515 21.3 7.565 24 12.255 24z"/>
                    <path fill="#FBBC05" d="M5.525 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62h-3.98a11.86 11.86 0 0 0 0 10.76l3.98-3.09z"/>
                    <path fill="#EA4335" d="M12.255 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C18.205 1.19 15.495 0 12.255 0c-4.69 0-8.74 2.7-10.71 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"/>
                  </svg>
                )}
                <span>Cadastrar com Google</span>
              </button>

              <div className="flex items-center gap-2.5 py-0.5">
                <div className="h-px flex-1 bg-[var(--mz-rule)]" />
                <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                  ou com e-mail
                </span>
                <div className="h-px flex-1 bg-[var(--mz-rule)]" />
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  Nome Completo
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <User className="w-4 h-4" />
                  </div>
                  <input
                    type="text"
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    disabled={isVerifying || authSuccess}
                    placeholder="Seu nome"
                    className="w-full pl-9 pr-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                </div>
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  E-mail (mesmo da compra, se assinou)
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Mail className="w-4 h-4" />
                  </div>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={isVerifying || authSuccess}
                    placeholder="seu.email@empresa.com.br"
                    className="w-full pl-9 pr-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                </div>
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  Criar Senha (mín. 8 caracteres)
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Lock className="w-4 h-4" />
                  </div>
                  <input
                    type={showPassword ? "text" : "password"}
                    required
                    minLength={8}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    disabled={isVerifying || authSuccess}
                    placeholder="Mínimo 8 caracteres"
                    className="w-full pl-9 pr-10 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute inset-y-0 right-0 pr-3 flex items-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                    tabIndex={-1}
                  >
                    {showPassword ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                  </button>
                </div>
              </div>

              <div id="clerk-captcha" />

              <button
                type="submit"
                disabled={isVerifying || authSuccess || !email || password.length < 8}
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {isVerifying ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Criando conta...</span>
                  </>
                ) : (
                  <>
                    <span>Continuar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setViewMode("login");
                  setErrorMessage("");
                  setSuccessBanner("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Já tenho conta · Voltar ao login
              </button>
            </form>
          ) : viewMode === "clerk_verify_signup" || viewMode === "clerk_verify_signin" ? (
            /* =================================================================
               ESTADO C4: VERIFICAÇÃO DE CÓDIGO DE E-MAIL (CLERK)
               ================================================================= */
            <form
              onSubmit={
                viewMode === "clerk_verify_signup"
                  ? handleClerkVerifySignUp
                  : handleClerkVerifySignIn
              }
              className="space-y-3.5"
            >
              <div className="text-center space-y-1 pb-1">
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  Confirme seu E-mail
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Digite o código de 6 dígitos enviado para <strong className="text-[var(--mz-text)]">{email}</strong>.
                </p>
              </div>

              <div>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <KeyRound className="w-4 h-4" />
                  </div>
                  <input
                    type="text"
                    maxLength={6}
                    autoFocus
                    value={clerkVerifyCode}
                    onChange={(e) => setClerkVerifyCode(e.target.value.replace(/\D/g, ""))}
                    disabled={isVerifying || authSuccess}
                    placeholder="000000"
                    className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center font-mono text-base tracking-[0.45em] text-[var(--mz-text)] placeholder:tracking-[0.45em] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] font-bold disabled:opacity-50"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={isVerifying || authSuccess || clerkVerifyCode.length !== 6}
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {authSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-white" />
                    <span>Acesso Autorizado!</span>
                  </>
                ) : isVerifying ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Confirmando...</span>
                  </>
                ) : (
                  <>
                    <span>Confirmar & Entrar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => {
                  setViewMode("login");
                  setClerkVerifyCode("");
                  setErrorMessage("");
                }}
                className="w-full text-center text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold transition-colors cursor-pointer pt-0.5"
              >
                &larr; Voltar ao login
              </button>
            </form>
          ) : (
            /* =================================================================
               ESTADO D: ENTRADA PRINCIPAL (CLERK PARA CLIENTES | AUTHENTICATOR PARA ADMIN)
               ================================================================= */
            <form onSubmit={handleLogin} className="space-y-3.5">
              {/* Login rápido de clientes via Clerk (oculto quando Admin/Staff é detectado) */}
              {authMode !== "access_code" && (
                <div className="space-y-3">
                  <button
                    type="button"
                    onClick={handleClerkGoogleLogin}
                    disabled={isClerkOAuthLoading || isVerifying || authSuccess}
                    className="w-full py-2.5 px-3 rounded-xl bg-[var(--mz-subtle)] hover:bg-[var(--mz-subtle)]/80 border border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50 text-xs font-semibold text-[var(--mz-text)] transition-all flex items-center justify-center gap-2.5 cursor-pointer disabled:opacity-50"
                  >
                    {isClerkOAuthLoading ? (
                      <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-gold-text)]" />
                    ) : (
                      <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
                        <path fill="#4285F4" d="M23.745 12.27c0-.79-.07-1.54-.19-2.27h-11.3v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"/>
                        <path fill="#34A853" d="M12.255 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96h-3.98v3.09C3.515 21.3 7.565 24 12.255 24z"/>
                        <path fill="#FBBC05" d="M5.525 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62h-3.98a11.86 11.86 0 0 0 0 10.76l3.98-3.09z"/>
                        <path fill="#EA4335" d="M12.255 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C18.205 1.19 15.495 0 12.255 0c-4.69 0-8.74 2.7-10.71 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"/>
                      </svg>
                    )}
                    <span>{isClerkOAuthLoading ? "Conectando..." : "Continuar com Google"}</span>
                  </button>

                  <div className="flex items-center gap-2.5">
                    <div className="h-px flex-1 bg-[var(--mz-rule)]" />
                    <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                      ou entre com e-mail
                    </span>
                    <div className="h-px flex-1 bg-[var(--mz-rule)]" />
                  </div>
                </div>
              )}

              {/* Campo E-mail com reconhecimento dinâmico */}
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mb-1">
                  E-mail
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                    <Mail className="w-4 h-4" />
                  </div>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => handleEmailChange(e.target.value)}
                    onBlur={() => checkEmailProfile(email)}
                    disabled={isVerifying || authSuccess}
                    placeholder="seu.email@empresa.com.br"
                    className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                  />
                </div>
              </div>

              {/* CAMPO DINÂMICO: Se Admin/Staff -> GOOGLE AUTHENTICATOR EXCLUSIVO */}
              {authMode === "access_code" ? (
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      Código de Acesso
                    </label>
                    <span className="inline-flex items-center gap-1 text-[9px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-[var(--mz-gold)]/10 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/20">
                      <ShieldCheck className="w-2.5 h-2.5" />
                      {detectedRoleLabel || "Administrador"} • Google Authenticator
                    </span>
                  </div>

                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-gold-text)]">
                      <KeyRound className="w-4 h-4" />
                    </div>
                    <input
                      type="text"
                      maxLength={6}
                      autoFocus
                      required
                      value={accessCode}
                      onChange={(e) =>
                        setAccessCode(e.target.value.replace(/\D/g, ""))
                      }
                      disabled={isVerifying || authSuccess}
                      placeholder="000000"
                      className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 text-center font-mono text-base tracking-[0.45em] text-[var(--mz-text)] placeholder:tracking-[0.45em] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] font-bold transition-all disabled:opacity-50 shadow-inner"
                    />
                  </div>

                  <div className="mt-1 flex items-center justify-between text-[10px] text-[var(--mz-muted)]">
                    <span>Exclusivo Admin · Abra o Google Authenticator</span>
                    <button
                      type="button"
                      onClick={() => {
                        setEmail("");
                        setAccessCode("");
                        setAuthMode("password");
                        setDetectedRoleLabel(null);
                      }}
                      className="text-[var(--mz-muted)] hover:text-[var(--mz-gold-text)] underline cursor-pointer"
                    >
                      Outro e-mail
                    </button>
                  </div>
                </div>
              ) : (
                /* CAMPO CONVENCIONAL: SENHA (CLERK / LEGADO) + ESQUECEU A SENHA */
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)]">
                      Senha
                    </label>
                    <button
                      type="button"
                      onClick={() => {
                        setViewMode("forgot_request");
                        setErrorMessage("");
                        setSuccessBanner("");
                      }}
                      className="text-[10px] font-semibold text-[var(--mz-gold-text)] hover:underline cursor-pointer"
                    >
                      Esqueceu a senha?
                    </button>
                  </div>

                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[var(--mz-muted)]">
                      <Lock className="w-4 h-4" />
                    </div>
                    <input
                      type={showPassword ? "text" : "password"}
                      required
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      disabled={isVerifying || authSuccess}
                      placeholder="••••••••"
                      className="w-full pl-9 pr-10 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-all font-medium disabled:opacity-50"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute inset-y-0 right-0 pr-3 flex items-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                      tabIndex={-1}
                      title={showPassword ? "Ocultar senha" : "Exibir senha"}
                    >
                      {showPassword ? (
                        <EyeOff className="w-3.5 h-3.5" />
                      ) : (
                        <Eye className="w-3.5 h-3.5" />
                      )}
                    </button>
                  </div>
                </div>
              )}

              {/* Botão de Submissão Unificado */}
              <button
                type="submit"
                disabled={
                  isVerifying ||
                  authSuccess ||
                  !email ||
                  (authMode === "access_code"
                    ? accessCode.length !== 6
                    : !password)
                }
                className={`w-full py-2.5 rounded-xl text-xs font-bold uppercase tracking-[0.14em] transition-all flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40 shadow-xs mt-1 ${
                  authSuccess ? "bg-emerald-600 text-white" : "mz-btn-primary"
                }`}
              >
                {authSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-white" />
                    <span>Acesso Autorizado...</span>
                  </>
                ) : isVerifying ? (
                  <>
                    <RotateCw className="w-4 h-4 animate-spin text-[var(--mz-action-accent)]" />
                    <span>Autenticando...</span>
                  </>
                ) : (
                  <>
                    <span>Entrar</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </>
                )}
              </button>

              {authMode !== "access_code" && (
                <>
                  {/* Aviso de Aderência Pagamento Asaas <-> Login Clerk */}
                  <div className="px-3 py-2 rounded-xl bg-[var(--mz-subtle)]/75 border border-[var(--mz-rule)] text-[10.5px] leading-relaxed text-[var(--mz-muted)] text-center">
                    Já assinou? Entre com o{" "}
                    <strong className="text-[var(--mz-text)]">
                      mesmo e-mail da compra
                    </strong>{" "}
                    para liberar seu plano na hora. Outros e-mails iniciam com{" "}
                    <strong className="text-[var(--mz-gold-text)]">
                      7 dias gratuitos
                    </strong>
                    .
                  </div>

                  <div className="pt-2.5 text-center border-t border-[var(--mz-rule)] mt-2">
                    <p className="text-[11px] text-[var(--mz-muted)]">
                      Ainda não tem acesso?{" "}
                      <button
                        type="button"
                        onClick={() => {
                          setViewMode("clerk_signup");
                          setErrorMessage("");
                          setSuccessBanner("");
                        }}
                        className="font-bold text-[var(--mz-gold-text)] hover:underline cursor-pointer"
                      >
                        Criar conta gratuita (7 dias) &rarr;
                      </button>
                    </p>
                  </div>
                </>
              )}
            </form>
          )}
        </motion.div>
      </main>

      {/* =====================================================================
          BASE: ASSINATURA MARCO ZERO
          ===================================================================== */}
      <footer className="w-full text-center text-[11px] text-[var(--mz-muted)] select-none z-20">
        Marco Zero © 2026
      </footer>
    </div>
  );
}
