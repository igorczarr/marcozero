"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { ShieldAlert, Activity, Lock, Mail, Key, Cpu, Network, ScanLine, ArrowRight } from "lucide-react";
import { motion, AnimatePresence, Variants } from "framer-motion";

// =========================================================================
// 0. BLINDAGEM DO LOGOTIPO (Fora do componente principal para evitar Re-renders)
// =========================================================================
const svgVariants: Variants = {
  hidden: { pathLength: 0, fill: "rgba(212, 175, 55, 0)", strokeOpacity: 0 },
  visible: { 
    pathLength: 1, 
    fill: "rgba(212, 175, 55, 1)", 
    strokeOpacity: 1,
    transition: { 
      pathLength: { duration: 3.5, ease: "easeInOut" },
      fill: { duration: 1.5, delay: 3.5, ease: "easeIn" },
      strokeOpacity: { duration: 0.5, ease: "easeOut" }
    }
  }
};

const VrticeLogoOriginal = ({ className = "" }: { className?: string }) => (
  <svg 
    version="1.1" 
    xmlns="http://www.w3.org/2000/svg" 
    xmlnsXlink="http://www.w3.org/1999/xlink" 
    viewBox="0 0 1080 1080" 
    xmlSpace="preserve"
    className={`w-full h-full overflow-visible ${className}`}
  >
    <g>
      <motion.path 
        variants={svgVariants} 
        initial="hidden" 
        animate="visible"
        stroke="#d4af37" 
        strokeWidth="8" 
        strokeLinecap="round" 
        strokeLinejoin="round" 
        className="drop-shadow-[0_0_15px_rgba(212,175,55,0.5)]"
        d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z" 
      />
      <motion.polygon 
        variants={svgVariants} 
        initial="hidden" 
        animate="visible"
        stroke="#d4af37" 
        strokeWidth="8" 
        strokeLinecap="round" 
        strokeLinejoin="round" 
        className="drop-shadow-[0_0_15px_rgba(212,175,55,0.5)]"
        points="483.8,719 536.4,625.2 539.3,625.3 593.4,719" 
      />
    </g>
  </svg>
);

export default function OrionSecurityTerminal() {
  const router = useRouter();

  // === STATE MACHINE: BOOT -> AUTH ===
  const [appState, setAppState] = useState<'booting' | 'auth'>('booting');
  const [logs, setLogs] = useState<string[]>([]);
  
  // === ESTADOS DO AUTENTICADOR (Credenciais Reais) ===
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isVerifying, setIsVerifying] = useState(false);
  const [authSuccess, setAuthSuccess] = useState(false);
  const [error, setError] = useState("");
  const [shake, setShake] = useState(false);
  
  // === ESTADOS DO 2FA ===
  const [requires2FA, setRequires2FA] = useState(false);
  const [twoFactorCode, setTwoFactorCode] = useState("");
  const [twoFactorMessage, setTwoFactorMessage] = useState("");
  const [isVerifying2FA, setIsVerifying2FA] = useState(false);

  useEffect(() => {
    // Purga tokens existentes ao entrar na página inicial de autenticação
    if (typeof window !== "undefined") {
      localStorage.removeItem("orion_token");
      sessionStorage.removeItem("orion_token");
    }
  }, []);

  // =========================================================================
  // 1. COREOGRAFIA DE BOOT CINEMATOGRÁFICO (Typewriter Effect Fluído)
  // =========================================================================
  useEffect(() => {
    if (appState !== 'booting') return;

    let isMounted = true;
    const activeTimeouts: NodeJS.Timeout[] = [];

    const bootSequence = [
      { text: "> ESTABELECENDO HANDSHAKE SECURE TLS 1.3...", delay: 500 },
      { text: "> INICIALIZANDO CÓRTEX DO ORÁCULO...", delay: 1500 },
      { text: "> VERIFICANDO INTEGRIDADE DA PLACA MÃE...", delay: 2500 },
      { text: "> SISTEMA OPERACIONAL VRTICE ORION ONLINE.", delay: 3500 },
      { text: "> PREPARANDO INTERFACE DE AUTENTICAÇÃO...", delay: 4500 }
    ];

    bootSequence.forEach(({ text, delay }) => {
      const t = setTimeout(() => {
        if (isMounted) setLogs(prev => [...prev, text]);
      }, delay);
      activeTimeouts.push(t);
    });

    const bootTimer = setTimeout(() => {
      if (isMounted) setAppState('auth');
    }, 5500); 
    activeTimeouts.push(bootTimer);

    return () => {
      isMounted = false;
      activeTimeouts.forEach(clearTimeout); 
    };
  }, [appState]);

  // =========================================================================
  // 2. MOTOR DE AUTENTICAÇÃO (Ligação ao Back-end Real)
  // =========================================================================
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;

    setIsVerifying(true);
    setError("");

    try {
      const formData = new URLSearchParams();
      formData.append("username", email);
      formData.append("password", password);

      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const response = await fetch(`${API_URL}/api/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData.toString(),
      });

      if (!response.ok) {
        throw new Error("Credenciais Inválidas ou Acesso Não Autorizado.");
      }

      const data = await response.json();

      if (data.requires_2fa) {
        setRequires2FA(true);
        if (data.message) setTwoFactorMessage(data.message);
        setIsVerifying(false);
        return;
      }

      setAuthSuccess(true);
      
      // 🛡️ O Cofre: Salva o TOKEN JWT REAL na sessão
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 1200);

    } catch (err: any) {
      setError(err.message || "Falha na comunicação com o servidor. Verifique a Placa Mãe.");
      setPassword("");
      setIsVerifying(false);
      
      // Feedback sensorial de erro (Shake effect)
      setShake(true);
      setTimeout(() => setShake(false), 500);
    }
  };

  const handleVerify2FA = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!twoFactorCode) return;

    setIsVerifying2FA(true);
    setError("");

    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const response = await fetch(`${API_URL}/api/auth/verify-2fa`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email,
          password: password,
          code: twoFactorCode
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        throw new Error(errorData?.detail || "Código de verificação inválido ou expirado.");
      }

      const data = await response.json();

      setAuthSuccess(true);
      sessionStorage.setItem("orion_token", data.access_token);
      localStorage.setItem("orion_token", data.access_token);

      setTimeout(() => {
        router.push("/dashboard");
      }, 1200);

    } catch (err: any) {
      setError(err.message || "Falha na comunicação com o servidor.");
      setTwoFactorCode("");
      setIsVerifying2FA(false);
      setShake(true);
      setTimeout(() => setShake(false), 500);
    }
  };

  return (
    <div className="h-screen w-screen bg-[#020202] flex relative overflow-hidden font-montserrat selection:bg-[#d4af37] selection:text-black">
      
      <AnimatePresence mode="wait">
        {/* =====================================================================
            FASE 1: PRE-LOADER (O BOOT CENTRALIZADO)
            ===================================================================== */}
        {appState === 'booting' && (
          <motion.div
            key="preloader"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0, scale: 1.05, filter: "blur(10px)" }}
            transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
            className="absolute inset-0 z-50 flex flex-col items-center justify-center bg-[#020202]"
          >
            {/* O Grid de Fundo do Preloader */}
            <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:40px_40px] [mask-image:radial-gradient(ellipse_60%_60%_at_50%_50%,#000_15%,transparent_100%)] pointer-events-none"></div>
            <motion.div animate={{ scale: [1, 1.1, 1], opacity: [0.2, 0.4, 0.2] }} transition={{ duration: 8, repeat: Infinity }} className="absolute w-[600px] h-[600px] bg-[#d4af37]/5 blur-[120px] rounded-full pointer-events-none" />

            {/* O Vosso Logotipo Animado (Intacto e Estável) */}
            <div className="w-48 h-48 md:w-64 md:h-64 relative drop-shadow-[0_0_40px_rgba(212,175,55,0.3)] mb-16 flex items-center justify-center z-10">
              <VrticeLogoOriginal />
            </div>
            
            <div className="w-full max-w-2xl flex flex-col items-center z-10 px-6">
              <div className="h-28 w-full flex flex-col justify-end items-center gap-2 overflow-hidden mb-6">
                <AnimatePresence mode="popLayout">
                  {logs.map((log, i) => (
                    <motion.div 
                      key={`log-${i}`}
                      initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -15 }}
                      transition={{ type: "spring", stiffness: 300, damping: 25 }}
                      className={`font-mono text-[10px] md:text-[11px] uppercase tracking-[0.2em] font-medium ${i === logs.length - 1 ? 'text-[#d4af37] drop-shadow-[0_0_8px_rgba(212,175,55,0.6)]' : 'text-gray-600'}`}
                    >
                      {log}
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
              {/* Barra de Progresso Fluída */}
              <div className="w-full max-w-[300px] h-[2px] bg-white/10 rounded-full overflow-hidden relative shadow-[0_0_15px_rgba(212,175,55,0.1)]">
                <motion.div 
                  initial={{ width: "0%" }} animate={{ width: "100%" }} transition={{ duration: 5.5, ease: "circInOut" }} 
                  className="absolute left-0 top-0 h-full bg-[#d4af37] shadow-[0_0_15px_#d4af37]"
                />
              </div>
            </div>
          </motion.div>
        )}

        {/* =====================================================================
            FASE 2: SPLIT-SCREEN CINEMATIC AUTHENTICATION
            ===================================================================== */}
        {appState === 'auth' && (
          <motion.div
            key="auth"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1 }}
            className="w-full h-full flex relative z-10"
          >
            {/* LADO ESQUERDO: Branding & Atmosfera (Oculto em Mobile) */}
            <div className="hidden lg:flex w-[55%] relative flex-col justify-between p-16 overflow-hidden border-r border-white/5 bg-[#020202]">
              {/* Imagem de Fundo Abstrata (Estilo Wall Street/Dados/Tech) */}
              <div 
                className="absolute inset-0 bg-cover bg-center bg-no-repeat opacity-40 mix-blend-luminosity transition-transform duration-[20s] hover:scale-105"
                style={{ backgroundImage: "url('https://images.unsplash.com/photo-1635070041078-e363dbe005cb?q=80&w=2070&auto=format&fit=crop')" }}
              ></div>
              {/* Overlay de Gradiente para garantir legibilidade do texto */}
              <div className="absolute inset-0 bg-gradient-to-t from-[#020202] via-[#020202]/80 to-transparent"></div>
              <div className="absolute inset-0 bg-gradient-to-r from-[#020202] via-transparent to-[#020202]/50"></div>
              
              {/* Grid Overlay Dinâmico */}
              <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:64px_64px] pointer-events-none"></div>

              {/* Topo Esquerdo: Logo Menor */}
              <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5, duration: 0.8 }} className="relative z-10 flex items-center gap-4">
                <div className="w-12 h-12">
                  <VrticeLogoOriginal />
                </div>
                <div className="flex flex-col">
                  <span className="font-abhaya text-xl tracking-widest text-white">VRTICE</span>
                  <span className="font-mono text-[8px] text-[#d4af37] uppercase tracking-[0.3em] font-bold">Growth Intelligence</span>
                </div>
              </motion.div>

              {/* Fundo Esquerdo: Manifesto */}
              <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.7, duration: 0.8 }} className="relative z-10 max-w-xl">
                <div className="flex items-center gap-3 mb-6">
                  <div className="h-[1px] w-12 bg-[#d4af37]"></div>
                  <span className="font-mono text-[9px] text-[#d4af37] uppercase tracking-[0.3em] font-bold">Orion OS v3.0</span>
                </div>
                <h1 className="font-abhaya text-5xl xl:text-6xl text-white font-bold leading-[1.1] mb-6 drop-shadow-lg">
                  Engenharia de<br/>
                  <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#d4af37] to-yellow-200">
                    Monopólio B2B.
                  </span>
                </h1>
                <p className="font-montserrat text-sm text-gray-400 leading-relaxed max-w-md border-l border-white/10 pl-4">
                  Infraestrutura de dados, automação invisível e neurociência aplicada. Transformamos audiência em ativos operacionais de alta liquidez.
                </p>
              </motion.div>
            </div>

            {/* LADO DIREITO: O Terminal de Autenticação */}
            <div className="w-full lg:w-[45%] bg-[#050505] flex flex-col justify-center items-center p-8 sm:p-16 relative">
              {/* Glow sutil focado no formulário */}
              <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-[#d4af37]/5 blur-[120px] rounded-full pointer-events-none"></div>

              <motion.div 
                animate={shake ? { x: [-10, 10, -10, 10, 0] } : {}}
                transition={{ duration: 0.4 }}
                className="w-full max-w-[400px] relative z-10"
              >
                {/* Cabeçalho do Formulário (Mobile mostra a logo, Desktop já tem na esquerda) */}
                <div className="flex flex-col items-start mb-10">
                  <div className="lg:hidden w-16 h-16 mb-6">
                    <VrticeLogoOriginal />
                  </div>
                  <h2 className="font-abhaya text-4xl text-white mb-2 tracking-wide">Acesso Restrito</h2>
                  <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-gray-500 font-bold flex items-center gap-2">
                    <ScanLine size={12} className="text-[#d4af37]"/> Identificação Necessária
                  </p>
                </div>

                {/* Tratamento de Erros Visual */}
                <AnimatePresence>
                  {error && (
                    <motion.div 
                      initial={{ opacity: 0, height: 0, marginBottom: 0 }} animate={{ opacity: 1, height: "auto", marginBottom: 24 }} exit={{ opacity: 0, height: 0, marginBottom: 0 }}
                      className="p-4 bg-red-950/20 border border-red-500/30 flex items-start gap-3 rounded-xl overflow-hidden"
                    >
                      <ShieldAlert className="text-red-500 shrink-0 mt-0.5" size={16} />
                      <p className="text-[11px] text-red-200/90 font-mono tracking-widest uppercase leading-relaxed">{error}</p>
                    </motion.div>
                  )}
                </AnimatePresence>

                {/* O Formulário Funcional */}
                <AnimatePresence mode="wait">
                  {!requires2FA ? (
                    <motion.form 
                      key="login-form"
                      initial={{ opacity: 0, x: -20 }} 
                      animate={{ opacity: 1, x: 0 }} 
                      exit={{ opacity: 0, x: 20 }}
                      transition={{ duration: 0.3 }}
                      onSubmit={handleLogin} 
                      className="space-y-6"
                    >
                  
                  {/* Input: Email */}
                  <div className="space-y-2">
                    <label className="text-[10px] uppercase tracking-[0.2em] font-bold text-gray-400 pl-1">E-mail Operacional</label>
                    <div className="relative group">
                      <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                        <Mail className="text-gray-500 group-focus-within:text-[#d4af37] transition-colors" size={18} />
                      </div>
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        disabled={isVerifying || authSuccess}
                        className="w-full bg-[#0a0a0a] border border-white/10 rounded-xl py-4 pl-12 pr-4 text-xs font-mono text-white focus:border-[#d4af37] focus:bg-[#020202] focus:ring-1 focus:ring-[#d4af37]/30 outline-none transition-all shadow-inner disabled:opacity-50"
                        placeholder="admin@vrtice.com.br"
                      />
                    </div>
                  </div>
                  
                  {/* Input: Senha */}
                  <div className="space-y-2">
                    <label className="text-[10px] uppercase tracking-[0.2em] font-bold text-gray-400 pl-1">Chave Criptográfica</label>
                    <div className="relative group">
                      <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                        <Key className="text-gray-500 group-focus-within:text-[#d4af37] transition-colors" size={18} />
                      </div>
                      <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        disabled={isVerifying || authSuccess}
                        className="w-full bg-[#0a0a0a] border border-white/10 rounded-xl py-4 pl-12 pr-4 text-xs font-mono text-white focus:border-[#d4af37] focus:bg-[#020202] focus:ring-1 focus:ring-[#d4af37]/30 outline-none transition-all shadow-inner disabled:opacity-50"
                        placeholder="••••••••"
                      />
                    </div>
                  </div>

                  {/* Botão Magnético de Ação */}
                  <motion.button 
                    whileTap={{ scale: 0.98 }}
                    type="submit"
                    disabled={isVerifying || authSuccess || !email || !password}
                    className={`w-full py-4.5 mt-4 font-bold text-[11px] uppercase tracking-[0.2em] transition-all rounded-xl flex items-center justify-center gap-3 disabled:cursor-not-allowed group relative overflow-hidden ${
                      authSuccess 
                        ? 'bg-[#10B981] text-black shadow-[0_0_30px_rgba(16,185,129,0.2)]' 
                        : 'bg-white text-black hover:bg-[#d4af37] shadow-[0_0_20px_rgba(255,255,255,0.1)] disabled:opacity-30 disabled:bg-white/5 disabled:text-gray-500 disabled:shadow-none'
                    }`}
                  >
                    {!authSuccess && !isVerifying && (
                      <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>
                    )}
                    
                    {authSuccess ? (
                      <><Lock size={16} className="opacity-80" /> <span>Conexão Estabelecida</span></>
                    ) : isVerifying ? (
                      <><Activity size={16} className="animate-spin text-current" /> <span>Validando Assinatura...</span></>
                    ) : (
                      <><span>Iniciar Sessão</span> <ArrowRight size={16} className="group-hover:translate-x-1 transition-transform"/></>
                    )}
                  </motion.button>
                </motion.form>
                ) : (
                  <motion.form 
                    key="2fa-form"
                    initial={{ opacity: 0, x: -20 }} 
                    animate={{ opacity: 1, x: 0 }} 
                    exit={{ opacity: 0, x: 20 }}
                    transition={{ duration: 0.3 }}
                    onSubmit={handleVerify2FA} 
                    className="space-y-6"
                  >
                    <div className="p-4 bg-[#d4af37]/10 border border-[#d4af37]/30 rounded-xl mb-4">
                      <p className="text-xs text-[#d4af37] font-mono leading-relaxed text-center">
                        {twoFactorMessage || "Digite o código de 6 dígitos de segurança."}
                      </p>
                    </div>
                    {/* Input: 2FA Code */}
                    <div className="space-y-2">
                      <label className="text-[10px] uppercase tracking-[0.2em] font-bold text-gray-400 pl-1">Código de Segurança</label>
                      <div className="relative group">
                        <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                          <ShieldAlert className="text-gray-500 group-focus-within:text-[#d4af37] transition-colors" size={18} />
                        </div>
                        <input
                          type="text"
                          value={twoFactorCode}
                          onChange={(e) => setTwoFactorCode(e.target.value)}
                          disabled={isVerifying2FA || authSuccess}
                          maxLength={6}
                          className="w-full bg-[#0a0a0a] border border-white/10 rounded-xl py-4 pl-12 pr-4 text-center tracking-[1em] font-mono text-white focus:border-[#d4af37] focus:bg-[#020202] focus:ring-1 focus:ring-[#d4af37]/30 outline-none transition-all shadow-inner disabled:opacity-50"
                          placeholder="000000"
                        />
                      </div>
                    </div>
                    {/* Botão de Verificação */}
                    <motion.button 
                      whileTap={{ scale: 0.98 }}
                      type="submit"
                      disabled={isVerifying2FA || authSuccess || twoFactorCode.length !== 6}
                      className={`w-full py-4.5 mt-4 font-bold text-[11px] uppercase tracking-[0.2em] transition-all rounded-xl flex items-center justify-center gap-3 disabled:cursor-not-allowed group relative overflow-hidden ${
                        authSuccess 
                          ? 'bg-[#10B981] text-black shadow-[0_0_30px_rgba(16,185,129,0.2)]' 
                          : 'bg-white text-black hover:bg-[#d4af37] shadow-[0_0_20px_rgba(255,255,255,0.1)] disabled:opacity-30 disabled:bg-white/5 disabled:text-gray-500 disabled:shadow-none'
                      }`}
                    >
                      {!authSuccess && !isVerifying2FA && (
                        <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>
                      )}
                      
                      {authSuccess ? (
                        <><Lock size={16} className="opacity-80" /> <span>Autenticação Completa</span></>
                      ) : isVerifying2FA ? (
                        <><Activity size={16} className="animate-spin text-current" /> <span>Validando Código...</span></>
                      ) : (
                        <><span>Verificar Código</span> <ArrowRight size={16} className="group-hover:translate-x-1 transition-transform"/></>
                      )}
                    </motion.button>
                    <div className="text-center mt-4">
                      <button 
                        type="button" 
                        onClick={() => { setRequires2FA(false); setTwoFactorCode(""); }} 
                        className="text-[9px] uppercase tracking-widest text-gray-500 hover:text-[#d4af37] transition-colors"
                      >
                        Cancelar
                      </button>
                    </div>
                  </motion.form>
                )}
                </AnimatePresence>
                
                {/* Rodapé de Status Tático */}
                <div className="mt-12 pt-6 border-t border-white/5 flex justify-between items-center text-[9px] font-mono text-gray-600 uppercase tracking-widest">
                  <div className="flex items-center gap-2">
                    <div className="w-1.5 h-1.5 bg-[#10B981] rounded-full shadow-[0_0_8px_#10B981] animate-pulse"></div> Sys: Online
                  </div>
                  <div className="flex items-center gap-2"><Network size={12} /> Orion Core</div>
                  <div className="flex items-center gap-2"><Cpu size={12} /> AES-256</div>
                </div>

              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}