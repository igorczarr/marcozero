"use client";

import { useState, useEffect } from "react";
import { motion, Variants, AnimatePresence } from "framer-motion";
import { 
  Radar, Fingerprint, Activity, Database, Crosshair, 
  Youtube, Twitter, Instagram, BrainCircuit,
  AlertTriangle, ShieldAlert, Sliders, PlayCircle, Target,
  Lock, RefreshCw
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";

// =========================================================================
// TIPAGEM DE DADOS (Conectado ao Backend)
// =========================================================================
interface SocialInsight {
  platform: string;
  quote: string;
  category: string;
  intensity: number;
}

interface TrendStrategy {
  estrategia_viral: string;
  topicos_analisados: number;
}

// Matriz Estática (Em uma V4 isto poderia vir de uma API de Influenciadores)
const authorityMatrix = [
  { name: "Alex Hormozi", platform: "YouTube / X", influence: "Absoluta (Oferta)", bias: "Lógica / Hard Truths" },
  { name: "Naval Ravikant", platform: "Podcast", influence: "Alta (Wealth)", bias: "Filosofia / Long-term" },
  { name: "Russell Brunson", platform: "Instagram", influence: "Média (Funis)", bias: "Resposta Direta" }
];

const viralVault = [
  { title: "The TRUTH About Building a $100M Business...", views: "2.4M", platform: "YouTube", hook: "Desmistificação de esforço vs alavancagem." },
  { title: "Stop doing this if you want to scale.", views: "850K", platform: "Instagram", hook: "Ataque direto à micro-gestão (Delegação)." },
  { title: "My exact funnel that generated $1M in 30 days.", views: "1.2M", platform: "YouTube", hook: "Prova social + Step-by-step framework." }
];

export default function ScoutPersonaPage() {
  const { tenantInfo } = useTenant();

  // Estados de Máquina e Dados
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const [insights, setInsights] = useState<SocialInsight[]>([]);
  const [trendStrategy, setTrendStrategy] = useState<TrendStrategy | null>(null);

  // Estados do Motor de Scanning
  const [isScanning, setIsScanning] = useState(false);

  // =========================================================================
  // MOTOR DE BUSCA (Fetch ao Córtex Scout)
  // =========================================================================
  const fetchScoutData = async () => {
    if (!tenantInfo) return;
    
    setIsLoading(true);
    setError(null);

    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");

      // 1. Busca os Insights de Social Listening (Dores capturadas)
      const resInsights = await fetch(`${API_URL}/api/scout/social-listening/${tenantInfo.id}`, {
        headers: { "Authorization": `Bearer ${token}` }
      });
      
      if (!resInsights.ok) throw new Error("Falha ao aceder ao Data Lake de Listening.");
      const dataInsights = await resInsights.json();
      setInsights(dataInsights.insights || []);

      // 2. Tenta buscar o Trend Hijacking (Requer IA)
      if (tenantInfo.social_handle) {
        try {
          const resTrends = await fetch(`${API_URL}/api/scout/trend-radar/${tenantInfo.social_handle}`, {
            headers: { "Authorization": `Bearer ${token}` }
          });
          if (resTrends.ok) {
            const dataTrends = await resTrends.json();
            setTrendStrategy(dataTrends);
          }
        } catch (trendErr) {
          console.warn("Trend Radar indisponível ou rate-limited.");
        }
      }

    } catch (err: any) {
      setError(err.message || "Anomalia na extração de dados do Córtex.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchScoutData();
  }, [tenantInfo]);

  // =========================================================================
  // GATILHO TÁTICO: DEEP SCAN (Acorda os Workers Python)
  // =========================================================================
  const triggerDeepScan = async () => {
    if (!tenantInfo) return;
    setIsScanning(true);
    
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = localStorage.getItem("orion_token");

      // Rota que criámos no main.py para forçar a cascata de OSINT e Scout
      const response = await fetch(`${API_URL}/api/workers/force-sync/${tenantInfo.id}`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` }
      });

      if (!response.ok) throw new Error("Falha ao acionar a cascata de satélites.");
      
      alert("✅ DEEP SCAN ACIONADO: Os robôs (OSINT e YouTube Radar) estão a varrer a web em background. Os novos dados aparecerão em breve.");
    } catch (err: any) {
      alert(`[ERRO NO MOTOR DE SCANNING] ${err.message}`);
    } finally {
      setIsScanning(false);
      // Força um refresh suave para tentar pegar os primeiros dados
      setTimeout(fetchScoutData, 5000); 
    }
  };

  // =========================================================================
  // CÁLCULO DINÂMICO DE SENTIMENTO
  // =========================================================================
  const painPoints = insights.filter(i => i.category === 'Dor/Objeção' || i.intensity > 7);
  const desires = insights.filter(i => i.category === 'Desejo' || i.category === 'Feedback');
  const negPercent = insights.length > 0 ? Math.round((painPoints.length / insights.length) * 100) : 0;
  const posPercent = insights.length > 0 ? Math.round((desires.length / insights.length) * 100) : 0;
  const neuPercent = 100 - negPercent - posPercent;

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
  // BARREIRAS DE ACESSO
  // =========================================================================
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-blue-500/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">RADAR DESATIVADO</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          Selecione um Lead na barra de comando para analisar o pulso psicográfico da audiência e o dossiê da Persona.
        </p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex flex-col gap-6 animate-pulse w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="w-64 h-12 bg-white/5 rounded-lg"></div>
          <div className="w-48 h-10 bg-white/5 rounded-lg"></div>
        </div>
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-7 h-96 bg-blue-900/5 rounded-2xl border border-blue-500/10 animate-shimmer"></div>
          <div className="xl:col-span-5 h-96 bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center glass-panel rounded-2xl border-dashed border-red-500/30 m-4 p-10">
        <ShieldAlert size={48} className="text-red-500 mb-6 drop-shadow-[0_0_15px_rgba(239,68,68,0.5)]" />
        <h2 className="font-abhaya text-3xl text-white mb-2 tracking-widest">FIREWALL DETETOU ANOMALIA</h2>
        <p className="font-mono text-[10px] uppercase tracking-widest text-gray-400 mb-8 max-w-md leading-relaxed">{error}</p>
        <button onClick={fetchScoutData} className="px-6 py-3 bg-red-500/10 text-red-400 border border-red-500/30 text-[10px] font-bold uppercase tracking-widest rounded-lg hover:bg-red-500 hover:text-white transition-all flex items-center gap-2">
          <RefreshCw size={14} /> Forçar Reconexão
        </button>
      </div>
    );
  }

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6">
      
      {/* =====================================================================
          1. HEADER TÁTICO & MOTOR DE SCANNING
          ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-pulse shadow-[0_0_8px_#3b82f6]"></div>
            <span className="font-mono text-[9px] text-blue-400 uppercase tracking-widest font-bold">
              Pilar 01 • Inteligência de Sombra (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            Scout & <span className="text-gray-500 drop-shadow-[0_0_15px_rgba(255,255,255,0.1)]">Persona</span>
          </h1>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3 bg-[#0a0a0a] border border-white/5 px-4 py-2.5 rounded-xl shadow-inner">
            <Database size={16} className="text-[#d4af37]" />
            <div className="flex flex-col">
              <span className="text-[8px] text-gray-500 uppercase font-bold tracking-widest">Data Lake Insights</span>
              <span className="text-xs font-mono text-white font-bold">{insights.length} Capturas</span>
            </div>
          </div>
          
          <button 
            onClick={triggerDeepScan}
            disabled={isScanning}
            className="flex items-center gap-2 bg-blue-600/10 border border-blue-500/30 text-blue-400 hover:bg-blue-600 hover:text-white px-6 py-3.5 rounded-xl text-[10px] font-bold uppercase tracking-widest transition-all shadow-[0_0_20px_rgba(59,130,246,0.15)] disabled:opacity-50 relative overflow-hidden group"
          >
            {!isScanning && <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>}
            {isScanning ? (
              <><Activity size={14} className="animate-spin" /> Mapeando Deep Web...</>
            ) : (
              <><Radar size={14} className="group-hover:rotate-180 transition-transform duration-700" /> Forçar Deep Scan (24h)</>
            )}
          </button>
        </div>
      </header>

      {/* =====================================================================
          2. O DOSSIÊ FBI E O RADAR DE PULSO DA AUDIÊNCIA
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
        
        {/* O Pulso (Data Lake Insights Real) */}
        <motion.div variants={itemVariants} className="xl:col-span-7 glass-panel border border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.4)] flex flex-col relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-64 h-64 bg-red-500/5 rounded-full blur-[80px] pointer-events-none group-hover:bg-red-500/10 transition-colors duration-700"></div>
          
          <div className="flex justify-between items-center p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] relative z-10">
            <h2 className="text-[11px] text-red-500 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <Activity size={16} /> Monitor de Dores (Web Scraping)
            </h2>
          </div>

          <div className="flex flex-col gap-6 flex-1 p-6 md:p-8 bg-black/40 z-10">
            {/* Medidor de Sentimento (Calculado) */}
            <div className="flex flex-col gap-2">
              <div className="flex justify-between text-[9px] uppercase tracking-widest font-bold text-gray-500 mb-1">
                <span className="text-[#10B981]">Desejos ({posPercent}%)</span>
                <span className="text-gray-500">Neutro ({neuPercent}%)</span>
                <span className="text-red-500 drop-shadow-[0_0_5px_rgba(239,68,68,0.5)]">Dores Latentes ({negPercent}%)</span>
              </div>
              <div className="w-full h-2.5 bg-[#050505] border border-white/5 rounded-full flex overflow-hidden shadow-inner">
                <motion.div initial={{ width: 0 }} animate={{ width: `${posPercent}%` }} transition={{ duration: 1.5 }} className="h-full bg-[#10B981]"></motion.div>
                <motion.div initial={{ width: 0 }} animate={{ width: `${neuPercent}%` }} transition={{ duration: 1.5 }} className="h-full bg-gray-600"></motion.div>
                <motion.div initial={{ width: 0 }} animate={{ width: `${negPercent}%` }} transition={{ duration: 1.5 }} className="h-full bg-red-500 shadow-[0_0_10px_#EF4444]"></motion.div>
              </div>
            </div>

            {/* Citações Reais da Web */}
            <div className="mt-2 bg-[#050505] p-5 rounded-2xl border border-white/5 flex flex-col gap-4 shadow-inner max-h-[250px] overflow-y-auto custom-scrollbar">
              <span className="text-[9px] text-gray-500 uppercase tracking-widest font-bold border-b border-white/5 pb-2">Interceptações Diretas (Voz do Cliente)</span>
              {insights.length > 0 ? (
                insights.map((insight, i) => (
                  <div key={i} className="flex flex-col gap-2 p-3 bg-[#121927]/60 rounded-xl border border-white/5 hover:border-red-500/30 transition-colors">
                    <div className="flex justify-between items-center">
                      <span className="text-[9px] font-bold uppercase tracking-widest text-red-400 flex items-center gap-1.5"><AlertTriangle size={10}/> {insight.category}</span>
                      <span className="text-[8px] font-mono text-gray-500 bg-black px-1.5 py-0.5 rounded border border-gray-800">{insight.platform}</span>
                    </div>
                    <p className="text-xs text-gray-300 font-montserrat italic border-l-2 border-red-500/40 pl-3 leading-relaxed">
                      "{insight.quote}"
                    </p>
                  </div>
                ))
              ) : (
                <div className="text-center text-[10px] text-gray-600 font-mono py-8 uppercase tracking-widest">
                  O Data Lake aguarda os satélites capturarem as dores. Pressione "Forçar Deep Scan".
                </div>
              )}
            </div>
          </div>
        </motion.div>

        {/* The Shadow Profile (FBI Dossier + Trends) */}
        <motion.div variants={itemVariants} className="xl:col-span-5 glass-panel border border-blue-500/20 rounded-3xl p-6 md:p-8 shadow-[inset_0_0_40px_rgba(59,130,246,0.05),0_20px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden group hover:border-blue-500/40 transition-colors">
          <div className="absolute top-0 left-0 w-1 h-full bg-blue-500 shadow-[0_0_15px_#3b82f6] opacity-60 group-hover:opacity-100 transition-opacity"></div>
          
          <div className="flex justify-between items-center mb-6 border-b border-white/5 pb-4 pl-2">
            <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <Fingerprint size={16} className="text-blue-500" /> Dossiê de Inteligência (IA)
            </h2>
            <span className="bg-blue-500/10 text-blue-400 border border-blue-500/20 px-2 py-0.5 rounded text-[8px] font-mono font-bold uppercase tracking-widest flex items-center gap-1 shadow-inner">
              <ShieldAlert size={10}/> Confidencial
            </span>
          </div>

          <div className="flex flex-col gap-6 flex-1 pl-2">
            
            {/* O Veredito de Tendências do Oráculo */}
            <div className="flex flex-col gap-3">
              <span className="text-[9px] text-blue-400 uppercase tracking-widest font-bold flex items-center gap-1.5"><BrainCircuit size={12}/> Estratégia de Infiltração (Trend Hijacking)</span>
              {trendStrategy ? (
                <div className="bg-[#121927] p-4 rounded-xl border border-blue-500/20 shadow-inner">
                  <p className="text-xs text-gray-300 font-montserrat leading-relaxed text-justify">
                    {trendStrategy.estrategia_viral}
                  </p>
                  <div className="mt-3 text-[8px] font-mono text-gray-500 flex items-center gap-1">
                    <Activity size={10} className="text-[#10B981]" /> Baseado em {trendStrategy.topicos_analisados} tendências das últimas 24h.
                  </div>
                </div>
              ) : (
                <div className="bg-[#0a0a0a] p-4 rounded-xl border border-white/5 text-[10px] font-mono text-gray-600 text-center shadow-inner">
                  Análise de Tendências em progresso ou limitador de API atingido.
                </div>
              )}
            </div>

            {/* Dores Principais Extraídas */}
            <div className="flex flex-col gap-3 mt-auto">
              <span className="text-[9px] text-gray-500 uppercase tracking-widest font-bold border-b border-white/5 pb-1">Diagnóstico Primário da Audiência</span>
              <div className="flex flex-col gap-2">
                <div className="flex items-start gap-3 bg-[#0a0a0a] p-3 rounded-lg border border-white/5 shadow-inner">
                  <AlertTriangle size={14} className="text-red-500 shrink-0 mt-0.5" />
                  <div className="flex flex-col">
                    <span className="text-[9px] text-gray-500 uppercase tracking-widest font-bold mb-0.5">Maior Fricção Identificada</span>
                    <span className="text-[11px] text-white font-bold leading-tight">
                      {insights.length > 0 ? insights.find(i => i.category.includes('Dor') || i.intensity > 7)?.quote.substring(0, 80) + "..." : "Aguardando volume de dados."}
                    </span>
                  </div>
                </div>
              </div>
            </div>

          </div>
        </motion.div>
      </section>

      {/* =====================================================================
          3. MATRIZ DE AUTORIDADE E VAULT DE VÍDEOS (Estável)
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-2 gap-6 items-stretch">
        
        {/* Authority Matrix */}
        <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.4)] overflow-hidden flex flex-col">
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex items-center justify-between">
            <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <BrainCircuit size={16} className="text-[#d4af37]" /> Mapa de Autoridades (Influência)
            </h2>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar bg-black/20">
            <div className="flex flex-col gap-3">
              {authorityMatrix.map((auth, i) => (
                <div key={i} className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-4 md:p-5 bg-[#121927]/80 backdrop-blur-md border border-white/5 rounded-2xl hover:border-[#d4af37]/40 transition-colors group shadow-sm">
                  <div className="flex flex-col gap-1">
                    <span className="text-sm font-bold text-white group-hover:text-[#d4af37] transition-colors">{auth.name}</span>
                    <span className="text-[9px] text-gray-500 font-mono uppercase flex items-center gap-1.5">
                      {auth.platform.includes('YouTube') ? <Youtube size={10}/> : <Twitter size={10}/>} {auth.platform}
                    </span>
                  </div>
                  <div className="flex flex-col md:items-end gap-1.5">
                    <span className="text-[10px] uppercase font-bold tracking-widest text-gray-400">Viés: <span className="text-white normal-case font-mono">{auth.bias}</span></span>
                    <span className="text-[9px] font-mono text-[#d4af37] bg-[#d4af37]/10 border border-[#d4af37]/20 px-2 py-0.5 rounded shadow-inner mt-0.5">Impacto: {auth.influence}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Viral Content Vault */}
        <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.4)] overflow-hidden flex flex-col">
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex items-center justify-between">
            <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <PlayCircle size={16} className="text-red-500" /> Cofre de Virais (Modelagem Padrão)
            </h2>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar bg-black/20">
            <div className="flex flex-col gap-4">
              {viralVault.map((video, i) => (
                <div key={i} className="flex flex-col gap-3 p-5 bg-[#121927]/80 backdrop-blur-md border border-white/5 rounded-2xl hover:border-red-500/40 transition-colors group cursor-pointer shadow-sm">
                  <div className="flex justify-between items-start">
                    <span className="text-xs font-bold text-white pr-4 leading-relaxed group-hover:text-red-400 transition-colors">{video.title}</span>
                    <span className="text-[10px] font-mono font-bold text-white bg-black px-2.5 py-1 rounded border border-gray-700 shrink-0 shadow-inner">{video.views}</span>
                  </div>
                  <div className="mt-1 pt-3 border-t border-white/5 flex flex-col sm:flex-row justify-between sm:items-end gap-3">
                    <span className="text-[9px] text-gray-400 font-mono flex items-center gap-1.5">
                      {video.platform === 'YouTube' ? <Youtube size={12} className="text-red-500"/> : <Instagram size={12} className="text-pink-500"/>} {video.platform}
                    </span>
                    <span className="text-[9px] uppercase font-bold tracking-widest text-gray-500 text-right">
                      Gancho (Hook): <span className="text-gray-300 normal-case block sm:inline mt-1 sm:mt-0">{video.hook}</span>
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

      </section>

    </motion.div>
  );
}