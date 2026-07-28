"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence, Variants } from "framer-motion";
import { 
  Zap, Target, ShieldCheck, Flame, GitMerge, Link2, 
  Search, Activity, FileJson, Layers, ShieldAlert, CheckCircle2,
  SlidersHorizontal, AlertTriangle, ArrowRight, Lock
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";

// =========================================================================
// TIPAGEM DE DADOS B2B (Neurociência da Conversão)
// =========================================================================
interface ConversionArchitecture {
  uniqueMechanism: {
    name: string;
    description: string;
  };
  offerEngineering: {
    guarantee: string;
    anchorEffect: string;
    packages: { name: string; price: string; type: 'decoy' | 'core' | 'anchor'; highlight?: string }[];
  };
  liquidCopy: { objection: string; refutation: string }[];
  remarketingHound: { day: string; angle: string; focus: string; color: string }[];
}

export default function ConversionWarRoomPage() {
  const { tenantInfo } = useTenant();

  // Estados de Máquina e Dados
  const [isLoading, setIsLoading] = useState(false);
  const [conversionData, setConversionData] = useState<ConversionArchitecture | null>(null);

  // Estados do Configurador de Pressão
  const [pressureLevel, setPressureLevel] = useState<number>(8);
  const [pressureTheme, setPressureTheme] = useState("text-[#10B981] bg-[#10B981]");
  
  // Estados da Auditoria Reversa (Scanner URL)
  const [lpUrl, setLpUrl] = useState("");
  const [isAuditing, setIsAuditing] = useState(false);
  const [auditResult, setAuditResult] = useState<string | null>(null);
  const [auditError, setAuditError] = useState<string | null>(null);
  
  // Estados de Exportação Assíncrona (A Bomba Nuclear)
  const [isExporting, setIsExporting] = useState(false);
  const [exportTaskId, setExportTaskId] = useState<string | null>(null);
  const [exportStatus, setExportStatus] = useState<string>("Standby");

  // =========================================================================
  // MOTOR DE BUSCA (Fetch ao Córtex do Fechador)
  // =========================================================================
  const fetchConversionData = async () => {
    if (!tenantInfo) return;
    setIsLoading(true);
    // Aqui conectaremos à futura rota do BD que guardará a Engenharia de Oferta, 
    // enquanto não existe, forçamos um "Empty State" elegante após o loading.
    setTimeout(() => {
      setConversionData(null); 
      setIsLoading(false);
    }, 1000);
  };

  useEffect(() => {
    if (tenantInfo) fetchConversionData();
  }, [tenantInfo]);

  // =========================================================================
  // REATIVIDADE DO CONFIGURADOR DE PRESSÃO
  // =========================================================================
  useEffect(() => {
    if (pressureLevel <= 3) setPressureTheme("text-blue-400 bg-blue-500 shadow-[0_0_15px_#3b82f6]");
    else if (pressureLevel <= 7) setPressureTheme("text-orange-400 bg-orange-500 shadow-[0_0_15px_#f97316]");
    else setPressureTheme("text-red-500 bg-red-600 shadow-[0_0_20px_#dc2626] animate-[pulse_1.5s_ease-in-out_infinite]");
  }, [pressureLevel]);

  const getPressureLabel = () => {
    if (pressureLevel <= 3) return "Evergreen (Autoridade Lógica)";
    if (pressureLevel <= 7) return "Campanha Ativa (Urgência Base)";
    return "Lançamento (Escassez Extrema / FOMO)";
  };

  // =========================================================================
  // AÇÃO TÁTICA: AUDITORIA REVERSA (Conectada à IA Tática)
  // =========================================================================
  const handleReverseAudit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!lpUrl || !tenantInfo) return;
    
    setIsAuditing(true);
    setAuditResult(null);
    setAuditError(null);
    
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");

      // Simulamos um insight pedindo taticamente a análise do concorrente baseado na URL
      const response = await fetch(`${API_URL}/api/ai/generate-tactical-copy/${tenantInfo.id}`, {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}` 
        },
        body: JSON.stringify({ 
          source_type: "insight", 
          content: `Realize uma Auditoria de Fricção (Hormozi) sobre esta URL de vendas: ${lpUrl}` 
        })
      });

      if (!response.ok) throw new Error("A IA falhou em quebrar a criptografia da Landing Page.");

      const result = await response.json();
      setAuditResult(result.data);
    } catch (err: any) {
      setAuditError(err.message);
    } finally {
      setIsAuditing(false);
    }
  };

  // =========================================================================
  // AÇÃO TÁTICA: O GATILHO ASSÍNCRONO (Dispara o Ghost Worker do Copy Chief)
  // =========================================================================
  const handleExport = async () => {
    if (!tenantInfo) return;
    setIsExporting(true);
    setExportStatus("Iniciando forja...");
    
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");

      const response = await fetch(`${API_URL}/api/copy-chief/generate/${tenantInfo.id}`, {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}` 
        },
        body: JSON.stringify({ 
          request_type: "funnel_architecture", 
          brief: "Gere um protocolo estruturado JSON contendo Script de VSL, Copy da LP e Sequência de Emails de Remarketing.",
          parameters: { pressureLevel }
        })
      });

      if (!response.ok) throw new Error("Falha ao injetar a tarefa na fila.");
      
      const { task_id } = await response.json();
      setExportTaskId(task_id);
    } catch (err: any) {
      alert(`[ERRO DE EXPORTAÇÃO] ${err.message}`);
      setIsExporting(false);
    }
  };

  // =========================================================================
  // POLLING: VERIFICA O GHOST WORKER
  // =========================================================================
  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    const checkTaskStatus = async () => {
      if (!exportTaskId) return;
      try {
        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
        const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");
        
        const res = await fetch(`${API_URL}/api/copy-chief/status/${exportTaskId}`, {
          headers: { "Authorization": `Bearer ${token}` }
        });
        
        const data = await res.json();
        
        if (data.status === "completed") {
          setIsExporting(false);
          setExportTaskId(null);
          setExportStatus("Protocolo Concluído.");
          // Simula o download do JSON
          alert("✅ PROTOCOLO KILL SHOT GERADO COM SUCESSO: [O ficheiro JSON será baixado automaticamente em breve].");
        } else if (data.status === "failed") {
          setIsExporting(false);
          setExportTaskId(null);
          setExportStatus("Falha na Forja.");
          alert(`[FALHA NO COPY CHIEF]: ${data.error}`);
        } else {
          setExportStatus("O Ghost Worker está forjando a arquitetura...");
        }
      } catch (e) {
        console.error("Polling error", e);
      }
    };

    if (exportTaskId) {
      interval = setInterval(checkTaskStatus, 3000);
    }
    
    return () => clearInterval(interval);
  }, [exportTaskId]);

  // =========================================================================
  // COREOGRAFIA (Framer Motion)
  // =========================================================================
  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
  };

  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 15 },
    visible: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  // =========================================================================
  // BARREIRA DE CONTEXTO & LOADING
  // =========================================================================
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-[#10B981]/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">SISTEMA EM ESPERA</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          Selecione um Lead na barra de comando global para auditar ou projetar a Engenharia Financeira da Oferta.
        </p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex flex-col gap-6 animate-pulse w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="w-64 h-12 bg-white/5 rounded-lg"></div>
          <div className="w-80 h-20 bg-white/5 rounded-xl"></div>
        </div>
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-5 h-64 bg-[#10B981]/5 rounded-2xl border border-[#10B981]/10 animate-shimmer relative overflow-hidden"></div>
          <div className="xl:col-span-7 h-64 bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
      </div>
    );
  }

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6">
      
      {/* =====================================================================
          1. HEADER TÁTICO & CONFIGURADOR DE PRESSÃO
          ===================================================================== */}
      <header className="flex flex-col xl:flex-row xl:items-end justify-between gap-8 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-[#10B981] rounded-full animate-pulse shadow-[0_0_8px_#10B981]"></div>
            <span className="font-mono text-[9px] text-[#10B981] uppercase tracking-widest font-bold">
              Pilar 06 • Engenharia Financeira (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            O <span className="text-[#10B981] drop-shadow-[0_0_15px_rgba(16,185,129,0.3)]">Fechador</span>
          </h1>
        </div>

        {/* The Pressure Configurator */}
        <motion.div variants={itemVariants} className="flex-1 max-w-xl glass-panel p-5 rounded-2xl">
          <div className="flex justify-between items-center mb-5">
            <h3 className="text-[9px] font-bold uppercase tracking-[0.2em] text-gray-400 flex items-center gap-2">
              <SlidersHorizontal size={14} className="text-[#10B981]" /> Pressão Algorítmica da Copy
            </h3>
            <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border border-white/10 shadow-inner ${pressureTheme.split(' ')[0]} ${pressureTheme.split(' ')[1].replace('bg-', 'bg-opacity-20 bg-')}`}>
              NÍVEL {pressureLevel}
            </span>
          </div>
          
          <div className="relative w-full h-2 bg-[#050505] rounded-full overflow-visible border border-white/10 shadow-inner mb-2">
            <input 
              type="range" min="1" max="10" value={pressureLevel} 
              onChange={(e) => setPressureLevel(Number(e.target.value))}
              disabled={isExporting}
              className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-20 disabled:cursor-not-allowed"
            />
            <div className={`absolute top-0 left-0 h-full rounded-full transition-all duration-300 ${pressureTheme.split(' ')[1]} ${pressureTheme.split(' ')[2] || ''}`} style={{ width: `${pressureLevel * 10}%` }}></div>
            {/* Custom Thumb Visual */}
            <div className={`absolute top-1/2 -translate-y-1/2 w-4 h-4 rounded-full border-2 border-black bg-white shadow-[0_0_15px_rgba(255,255,255,0.8)] transition-all duration-300 pointer-events-none`} style={{ left: `calc(${pressureLevel * 10}% - 8px)` }}></div>
          </div>
          
          <div className="flex justify-between mt-2">
            <span className="text-[8px] text-gray-600 font-mono uppercase tracking-widest font-bold">Lógica</span>
            <span className="text-[9px] text-white font-mono uppercase tracking-widest font-bold drop-shadow-sm">{getPressureLabel()}</span>
            <span className="text-[8px] text-gray-600 font-mono uppercase tracking-widest font-bold">Escassez</span>
          </div>
        </motion.div>
      </header>

      {/* =====================================================================
          RENDERIZAÇÃO CONDICIONAL: SE A ENGENHARIA AINDA NÃO EXISTE (Empty State)
          ===================================================================== */}
      {!conversionData ? (
        <div className="glass-panel rounded-3xl flex flex-col items-center justify-center py-24 text-center border-dashed border-white/10 m-4 relative overflow-hidden">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-[#10B981]/5 blur-[100px] rounded-full pointer-events-none"></div>
          <Target size={56} className="text-[#10B981]/30 mb-6 relative z-10" />
          <h3 className="font-abhaya text-3xl text-white mb-3 relative z-10 tracking-wide">Engenharia de Oferta Ausente</h3>
          <p className="text-[11px] text-gray-400 font-mono mb-8 max-w-md leading-relaxed relative z-10 uppercase tracking-widest">
            A arquitetura de conversão para o cliente <strong className="text-white">[{tenantInfo.name}]</strong> ainda não foi projetada.
          </p>
          <button 
             onClick={() => alert("Módulo Criador de Arquitetura em Desenvolvimento...")}
             className="px-8 py-4 bg-[#10B981]/10 text-[#10B981] border border-[#10B981]/30 text-[10px] font-bold uppercase tracking-widest rounded-xl hover:bg-[#10B981] hover:text-black transition-all shadow-[0_0_20px_rgba(16,185,129,0.15)] flex items-center gap-2 relative z-10"
          >
            <Layers size={14} /> Construir Oferta do Zero
          </button>
        </div>
      ) : (
        /* =====================================================================
           2. A OFERTA (MECANISMO, DECOY PRICING & INVERSÃO DE RISCO)
           ===================================================================== */
        <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
          
          {/* O Mecanismo Único */}
          <motion.div variants={itemVariants} className="xl:col-span-5 glass-panel border-[#10B981]/20 rounded-2xl p-6 md:p-8 shadow-[0_15px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden group hover:border-[#10B981]/40 transition-colors">
            <div className="absolute top-0 right-0 w-32 h-32 bg-[#10B981]/10 rounded-full blur-[40px] pointer-events-none group-hover:bg-[#10B981]/15 transition-colors"></div>
            
            <div className="flex items-center justify-between mb-6 border-b border-white/5 pb-4 relative z-10">
              <h2 className="text-[10px] text-[#10B981] uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                <Zap size={14} /> Mecanismo Único (Diferenciação)
              </h2>
              <span className="text-[8px] font-mono bg-[#10B981]/10 text-[#10B981] border border-[#10B981]/30 px-2 py-0.5 rounded shadow-sm">Blue Ocean</span>
            </div>

            <div className="flex flex-col gap-4 relative z-10 flex-1">
              <div className="bg-[#050505]/80 p-5 rounded-xl border border-white/5 shadow-inner">
                <span className="text-xs font-bold text-white mb-3 block">{conversionData.uniqueMechanism.name}</span>
                <p className="font-montserrat text-[11px] text-gray-400 leading-relaxed italic border-l-2 border-[#10B981] pl-3">
                  "{conversionData.uniqueMechanism.description}"
                </p>
              </div>
              
              <div className="mt-auto bg-[#10B981]/5 border border-[#10B981]/20 p-5 rounded-xl flex flex-col gap-2">
                <span className="text-[9px] text-[#10B981] uppercase tracking-[0.2em] font-bold flex items-center gap-2"><ShieldCheck size={12}/> Inversão de Risco Assimétrica</span>
                <p className="font-mono text-xs text-white font-bold drop-shadow-md">
                  "{conversionData.offerEngineering.guarantee}"
                </p>
              </div>
            </div>
          </motion.div>

          {/* Decoy Pricing Architecture */}
          <motion.div variants={itemVariants} className="xl:col-span-7 glass-panel rounded-2xl p-6 md:p-8 shadow-[0_15px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden">
            <div className="flex items-center justify-between mb-6 border-b border-white/5 pb-4">
              <h2 className="text-[10px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                <Target size={14} className="text-blue-400" /> Arquitetura Pre-Suasion (Efeito Isca)
              </h2>
            </div>

            <div className="flex flex-col md:flex-row gap-4 relative z-10 flex-1">
              {conversionData.offerEngineering.packages.map((pkg, i) => (
                <div key={i} className={`flex-1 flex flex-col p-6 rounded-2xl border relative transition-all duration-300 ${
                  pkg.type === 'core' 
                    ? 'bg-gradient-to-b from-[#10B981]/10 to-[#050505] border-[#10B981]/40 shadow-[0_10px_30px_rgba(16,185,129,0.15)] scale-[1.02] z-10' 
                    : 'bg-[#050505] border-white/5 opacity-70 hover:opacity-100 hover:border-white/10 shadow-inner'
                }`}>
                  {pkg.type === 'core' && <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-[#10B981] text-black text-[8px] font-bold uppercase tracking-widest px-3 py-1 rounded shadow-md">OFERTA ALVO</div>}
                  
                  <span className="text-[10px] text-gray-400 uppercase tracking-[0.2em] font-bold mb-3 text-center mt-2">{pkg.name}</span>
                  <span className={`text-3xl font-mono font-bold text-center mb-5 tracking-tighter ${pkg.type === 'decoy' ? 'line-through text-gray-600' : 'text-white'}`}>{pkg.price}</span>
                  
                  {pkg.highlight && (
                    <div className="mt-auto bg-[#10B981]/20 border border-[#10B981]/30 p-2.5 rounded-lg text-center text-[9px] font-mono text-[#10B981] font-bold shadow-inner">
                      {pkg.highlight}
                    </div>
                  )}
                </div>
              ))}
            </div>
            
            <div className="mt-6 pt-5 border-t border-white/5 bg-black/20 p-4 rounded-xl">
              <p className="text-[9px] font-mono text-gray-500 uppercase tracking-widest leading-relaxed">
                <strong className="text-[#d4af37]">Lógica IA:</strong> {conversionData.offerEngineering.anchorEffect}
              </p>
            </div>
          </motion.div>

        </section>
      )}

      {/* =====================================================================
          3. A BOMBA NUCLEAR E AUDITORIA REVERSA (O Terminal de Execução)
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
        
        {/* A Bomba Nuclear (Exportação 1-Click Ligada ao Worker) */}
        <motion.div variants={itemVariants} className="xl:col-span-8 flex flex-col gap-6 h-full">
          <div className="glass-panel flex-1 rounded-3xl p-8 md:p-12 flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute inset-0 bg-[linear-gradient(rgba(16,185,129,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(16,185,129,0.02)_1px,transparent_1px)] bg-[size:24px_24px] pointer-events-none"></div>
            
            <button 
              onClick={handleExport} disabled={isExporting}
              className={`w-full py-8 text-black font-abhaya text-2xl md:text-3xl tracking-widest font-bold rounded-2xl transition-all flex items-center justify-center gap-4 overflow-hidden relative z-10 ${
                isExporting 
                  ? "bg-[#10B981]/20 text-[#10B981] border border-[#10B981]/30 cursor-not-allowed shadow-[0_0_30px_rgba(16,185,129,0.2)]" 
                  : "bg-gradient-to-r from-[#10B981] to-[#047857] shadow-[0_0_50px_rgba(16,185,129,0.3)] hover:shadow-[0_0_80px_rgba(16,185,129,0.5)] group-hover:scale-[1.01]"
              }`}
            >
              {!isExporting && <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>}
              
              {isExporting ? (
                <><Activity size={28} className="animate-spin" /> {exportStatus.toUpperCase()}</>
              ) : (
                <><FileJson size={28} /> EXPORTAR ARQUITETURA (KILL SHOT)</>
              )}
            </button>
            <p className="text-center text-[10px] font-mono text-gray-500 uppercase tracking-widest mt-6 max-w-lg leading-relaxed relative z-10">
              O Copy Chief processará: Script VSL (Modular), Copy da Landing Page, Sequência de Escalada (Emails) e Scripts Táticos de WhatsApp.
            </p>
          </div>
        </motion.div>

        {/* Auditoria Reversa (Scanner URL Real) */}
        <motion.div variants={itemVariants} className="xl:col-span-4 bg-[#0a0a0a] border border-red-500/20 rounded-3xl p-6 shadow-[inset_0_0_30px_rgba(239,68,68,0.05),0_15px_40px_rgba(0,0,0,0.4)] relative overflow-hidden flex flex-col h-full">
          {/* Scanline Effect */}
          <div className="absolute inset-0 bg-[linear-gradient(transparent_50%,rgba(0,0,0,0.25)_50%)] bg-[length:100%_4px] pointer-events-none opacity-10"></div>
          
          <div className="flex items-center gap-2 mb-5 border-b border-red-500/10 pb-4 relative z-10">
            <AlertTriangle size={14} className="text-red-500" />
            <h3 className="font-montserrat text-[10px] font-bold uppercase tracking-[0.2em] text-red-500">
              Auditoria Reversa (URL Scanner)
            </h3>
          </div>
          
          <form onSubmit={handleReverseAudit} className="flex flex-col gap-4 relative z-10">
            <div className="relative">
              <Link2 size={12} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-600" />
              <input 
                type="url" required value={lpUrl} onChange={(e) => setLpUrl(e.target.value)}
                disabled={isAuditing}
                placeholder="https://pagina-alvo.com..."
                className="w-full bg-[#020202] border border-white/10 rounded-xl py-3.5 pl-10 pr-4 text-[10px] font-mono text-white focus:border-red-500 outline-none transition-colors shadow-inner disabled:opacity-50"
              />
            </div>
            <button 
              type="submit" disabled={isAuditing || !lpUrl}
              className="w-full py-3 bg-red-600/10 border border-red-500/40 text-red-400 font-bold text-[9px] uppercase tracking-[0.2em] rounded-xl hover:bg-red-600 hover:text-white transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {isAuditing ? <><Activity size={14} className="animate-spin"/> Desencriptando...</> : <><Search size={14}/> Raio-X Gemini</>}
            </button>
          </form>

          {/* Resultado do Scanner */}
          <div className="flex-1 mt-4 relative z-10">
            {auditError && !isAuditing && (
              <div className="bg-red-950/30 border border-red-500/30 p-3 rounded-lg text-[9px] font-mono text-red-300">
                [ERRO DO RADAR]: {auditError}
              </div>
            )}
            
            <AnimatePresence>
              {auditResult && !isAuditing && !auditError && (
                <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="h-full bg-red-500/5 border border-red-500/20 p-4 rounded-xl overflow-y-auto custom-scrollbar">
                  <p className="font-montserrat text-[10px] leading-relaxed text-red-100">
                    <strong className="text-white block mb-2 font-mono uppercase tracking-widest text-[9px] border-b border-red-500/20 pb-1">Veredito da IA:</strong>
                    {auditResult}
                  </p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </motion.div>

      </section>
    </motion.div>
  );
}