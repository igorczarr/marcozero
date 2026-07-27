"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence, Variants } from "framer-motion";
import { 
  Globe, DollarSign, Target, ShieldCheck, AlertTriangle, Play, 
  FileText, Activity, RefreshCw, Info, ArrowUpRight
} from "lucide-react";
import { OrionAPI } from "@/lib/api";

// =========================================================================
// TIPAGEM DE DADOS (Córtex de Interface)
// =========================================================================
interface GlobalMetrics {
  contentProduced: string;
  totalViews: string;
  managedAdSpend: string;
  globalRoas: string;
}

interface OrganicData {
  label: string;
  value: string;
  growth: string;
  share: number;
  color: string;
}

interface Critique {
  client: string;
  issue: string;
  impact: string;
  action: string;
  status: "Crítico" | "Alerta" | string;
}

interface PortfolioItem {
  id: string;
  name: string;
  niche: string;
  content: string;
  views: string;
  ads: string;
  roas: string;
  status: string;
}

interface DashboardPayload {
  globalMetrics: GlobalMetrics;
  organicData: OrganicData[];
  selfCritique: Critique[];
  portfolioMatrix: PortfolioItem[];
}

export default function TrackrecordGodMode() {
  const [timeframe, setTimeframe] = useState("all-time");
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [data, setData] = useState<DashboardPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  // =========================================================================
  // MOTOR DE BUSCA (Fetch ao FastAPI)
  // =========================================================================
  const fetchDashboardData = async (isManualRefresh = false) => {
    if (isManualRefresh) setIsRefreshing(true);
    else setIsLoading(true);
    setError(null);

    try {
      const jsonData = await OrionAPI.getDashboardGlobal(timeframe);
      setData(jsonData);
    } catch (err: any) {
      console.error("[Orion Telemetry Error]:", err);
      setError(err.message || "Falha na comunicação com os servidores VRTICE.");
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  // Efeito de Carga Inicial e Reatividade de Timeframe
  useEffect(() => {
    fetchDashboardData();
  }, [timeframe]);

  // =========================================================================
  // COREOGRAFIA DE ANIMAÇÃO (Framer Motion)
  // =========================================================================
  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.08 } }
  };

  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 15 },
    visible: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  // =========================================================================
  // RENDERIZAÇÃO CONDICIONAL: SKELETONS (Mascaramento de Latência)
  // =========================================================================
  if (isLoading && !data) {
    return (
      <div className="flex flex-col gap-6 animate-pulse">
        <header className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="w-64 h-12 bg-white/5 rounded-lg"></div>
          <div className="w-48 h-8 bg-white/5 rounded-lg"></div>
        </header>
        <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map(i => <div key={i} className="h-36 bg-white/5 rounded-2xl border border-white/5"></div>)}
        </section>
        <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
          <div className="xl:col-span-8 h-64 bg-white/5 rounded-2xl border border-white/5"></div>
          <div className="xl:col-span-4 h-64 bg-white/5 rounded-2xl border border-white/5"></div>
        </section>
        <div className="h-80 bg-white/5 rounded-2xl border border-white/5"></div>
      </div>
    );
  }

  // =========================================================================
  // ESTADO DE ERRO (Proteção B2B)
  // =========================================================================
  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center">
        <AlertTriangle size={48} className="text-red-500 mb-4" />
        <h2 className="font-abhaya text-3xl text-white mb-2 tracking-widest">FALHA DE LIGAÇÃO</h2>
        <p className="font-mono text-[10px] uppercase tracking-widest text-gray-500 mb-6">{error}</p>
        <button onClick={() => fetchDashboardData(true)} className="px-6 py-3 bg-[#d4af37]/10 text-[#d4af37] border border-[#d4af37]/30 text-[10px] font-bold uppercase tracking-widest rounded-lg hover:bg-[#d4af37] hover:text-black transition-colors flex items-center gap-2">
          <RefreshCw size={14} className={isRefreshing ? "animate-spin" : ""} /> Tentar Reconexão
        </button>
      </div>
    );
  }

  // Proteção Final de Null Check
  if (!data) return null;

  return (
    <motion.div 
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="flex flex-col gap-6 relative"
    >
      {/* =====================================================================
          1. HEADER TÁTICO & CONTROLES GLOBAIS
          ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-[#d4af37] rounded-full animate-pulse shadow-[0_0_8px_#d4af37]"></div>
            <span className="font-mono text-[9px] text-[#d4af37] uppercase tracking-widest font-bold">
              Painel de Autoavaliação & Monopólio
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            Global <span className="text-gray-500">Trackrecord</span>
          </h1>
        </div>

        <div className="flex items-center gap-4">
          <button 
            onClick={() => fetchDashboardData(true)}
            disabled={isRefreshing}
            className="w-8 h-8 rounded-lg border border-white/5 bg-[#0a0a0a] flex items-center justify-center text-gray-500 hover:text-white hover:border-[#d4af37]/50 transition-colors shadow-inner disabled:opacity-50"
          >
            <RefreshCw size={14} className={isRefreshing ? "animate-spin text-[#d4af37]" : ""} />
          </button>
          
          <div className="flex items-center bg-[#0a0a0a] border border-white/5 rounded-lg p-1 shadow-inner">
            <button onClick={() => setTimeframe('30d')} className={`px-4 py-1.5 text-[9px] uppercase font-bold tracking-widest rounded transition-all ${timeframe === '30d' ? 'bg-white/10 text-white shadow-sm' : 'text-gray-600 hover:text-gray-300'}`}>30 Dias</button>
            <button onClick={() => setTimeframe('ytd')} className={`px-4 py-1.5 text-[9px] uppercase font-bold tracking-widest rounded transition-all ${timeframe === 'ytd' ? 'bg-white/10 text-white shadow-sm' : 'text-gray-600 hover:text-gray-300'}`}>YTD</button>
            <button onClick={() => setTimeframe('all-time')} className={`px-4 py-1.5 text-[9px] uppercase font-bold tracking-widest rounded transition-all ${timeframe === 'all-time' ? 'bg-[#d4af37]/20 text-[#d4af37] border border-[#d4af37]/30 shadow-[0_0_10px_rgba(212,175,55,0.2)]' : 'text-gray-600 hover:text-gray-300'}`}>All-Time</button>
          </div>
        </div>
      </header>

      {/* =====================================================================
          2. THE HUD (KPIs Globais Integrados)
          ===================================================================== */}
      <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
        <KPICard 
          title="Peças de Conteúdo (Total)" 
          value={data.globalMetrics.contentProduced} 
          subtitle="Vídeos, Artigos, Copys" 
          icon={<FileText size={16} />} 
          color="text-[#d4af37]" 
        />
        <KPICard 
          title="Atenção Capturada (Views)" 
          value={data.globalMetrics.totalViews} 
          subtitle="Impacto Orgânico + Pago" 
          icon={<Globe size={16} />} 
          color="text-blue-400" 
        />
        <KPICard 
          title="Capital Gerido (Ad Spend)" 
          value={data.globalMetrics.managedAdSpend} 
          subtitle="Alocação em Mídia Externa" 
          icon={<DollarSign size={16} />} 
          color="text-gray-300" 
        />
        <KPICard 
          title="Alpha Gerado (ROAS Médio)" 
          value={data.globalMetrics.globalRoas} 
          subtitle="Performance do Portfólio" 
          icon={<Target size={16} />} 
          color="text-[#10B981]" 
        />
      </section>

      {/* =====================================================================
          3. O CÉREBRO: DISTRIBUIÇÃO ORGÂNICA & A AUTO-CRÍTICA
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
        
        {/* Gráfico de Densidade de Produção */}
        <motion.div variants={itemVariants} className="xl:col-span-8 glass-panel p-6 rounded-2xl flex flex-col relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/5 rounded-full blur-[80px] pointer-events-none transition-opacity duration-700 group-hover:opacity-100 opacity-50"></div>
          
          <div className="flex justify-between items-center mb-6 border-b border-white/5 pb-4 relative z-10">
            <h2 className="text-[10px] text-gray-400 uppercase tracking-widest font-bold flex items-center gap-2 group-hover:text-gray-300 transition-colors">
              <Play size={14} className="text-blue-400" /> Distribuição de Conteúdo & Tráfego Orgânico
            </h2>
            <div className="group/tooltip relative flex items-center">
              <Info size={12} className="text-gray-500 cursor-pointer hover:text-[#d4af37]" />
              <div className="absolute right-0 top-6 w-48 p-2 bg-black border border-white/10 rounded-lg shadow-xl opacity-0 invisible group-hover/tooltip:opacity-100 group-hover/tooltip:visible transition-all text-[8px] font-mono text-gray-400 z-50">
                Dados agregados em tempo real de todos os nós conectados.
              </div>
            </div>
          </div>

          <div className="flex-1 flex flex-col justify-center gap-6 relative z-10">
            {data.organicData.map((item, i) => (
              <div key={i} className="flex flex-col gap-2">
                <div className="flex justify-between items-end">
                  <span className="text-xs font-bold text-white tracking-wide">{item.label}</span>
                  <div className="flex items-center gap-4">
                    <span className="font-mono text-sm font-bold text-white">{item.value}</span>
                    <span className="text-[9px] font-mono text-[#10B981] bg-[#10B981]/10 px-1.5 py-0.5 rounded border border-[#10B981]/20 shadow-inner">
                      {item.growth}
                    </span>
                  </div>
                </div>
                <div className="w-full h-1.5 bg-[#0a0a0a] border border-white/5 rounded-full overflow-hidden shadow-inner">
                  <motion.div 
                    initial={{ width: 0 }} animate={{ width: `${item.share}%` }} transition={{ duration: 1.5, delay: i * 0.15, ease: "easeOut" }}
                    className={`h-full ${item.color} shadow-[0_0_10px_currentColor]`}
                  />
                </div>
              </div>
            ))}
            
            {data.organicData.length === 0 && (
              <div className="text-center text-[10px] text-gray-500 font-mono py-10 border border-dashed border-white/10 rounded-xl bg-white/5">
                Nenhuma peça de conteúdo distribuída no período.
              </div>
            )}
          </div>
        </motion.div>

        {/* O Motor de Auto-Crítica (Self-Healing Watcher) */}
        <motion.div variants={itemVariants} className="xl:col-span-4 bg-red-950/10 backdrop-blur-xl border border-red-500/20 p-6 rounded-2xl shadow-[inset_0_0_30px_rgba(239,68,68,0.05)] flex flex-col relative overflow-hidden group hover:border-red-500/30 transition-colors">
          <div className="absolute top-0 right-0 w-1 h-full bg-red-500 shadow-[0_0_15px_#EF4444] opacity-50 group-hover:opacity-100 transition-opacity"></div>
          
          <div className="flex justify-between items-center mb-6 border-b border-red-500/10 pb-4">
            <h2 className="text-[10px] text-red-500 uppercase tracking-widest font-bold flex items-center gap-2">
              <AlertTriangle size={14} /> Orion Self-Critique Engine
            </h2>
          </div>
          
          <p className="text-[10px] text-gray-400 leading-relaxed mb-4">
            Auditoria ativa do Portfólio. O sistema mapeia gargalos de performance que requerem intervenção humana ou ajuste nos robôs RPA.
          </p>

          <div className="flex flex-col gap-3 flex-1 overflow-y-auto custom-scrollbar pr-2">
            {data.selfCritique.map((critique, i) => (
              <div key={i} className="bg-[#0a0a0a] border border-white/5 p-4 rounded-xl hover:border-red-500/30 transition-colors group/card cursor-default shadow-inner">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-bold text-white truncate max-w-[150px] group-hover/card:text-red-400 transition-colors">{critique.client}</span>
                  <span className={`text-[8px] font-mono uppercase tracking-widest font-bold px-2 py-0.5 rounded border ${critique.status === 'Crítico' ? 'text-red-400 bg-red-500/10 border-red-500/30 animate-pulse' : 'text-yellow-400 bg-yellow-500/10 border-yellow-500/30'}`}>
                    {critique.status}
                  </span>
                </div>
                <div className="flex flex-col gap-1.5 mt-3">
                  <span className="text-[9px] text-gray-500 uppercase tracking-widest">Problema: <strong className="text-gray-200 normal-case">{critique.issue}</strong></span>
                  <span className="text-[9px] text-gray-500 uppercase tracking-widest">Impacto: <strong className="text-gray-200 normal-case">{critique.impact}</strong></span>
                </div>
                <div className="mt-3 pt-3 border-t border-white/5 flex items-start gap-2">
                  <Activity size={10} className="text-[#d4af37] shrink-0 mt-0.5" />
                  <div className="flex flex-col">
                    <span className="text-[8px] text-[#d4af37] font-mono uppercase tracking-widest block mb-0.5">Sugestão IA:</span>
                    <span className="text-[10px] text-white font-bold leading-tight">{critique.action}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

      </section>

      {/* =====================================================================
          4. MATRIZ DE PORTFÓLIO (Data Table Cinematográfica)
          ===================================================================== */}
      <motion.section variants={itemVariants} className="glass-panel rounded-2xl overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
        <div className="p-6 border-b border-white/5 bg-[#0a0a0a] flex items-center justify-between">
          <h2 className="text-[10px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
            <ShieldCheck size={14} className="text-[#10B981]" /> Client Portfolio Matrix (Live Data)
          </h2>
          <button className="text-[8px] font-mono font-bold uppercase tracking-widest bg-white/5 hover:bg-white/10 text-gray-400 px-3 py-1.5 rounded transition-colors flex items-center gap-1">
            Exportar CSV <ArrowUpRight size={10} />
          </button>
        </div>
        
        <div className="overflow-x-auto custom-scrollbar">
          <table className="w-full text-left border-collapse min-w-[800px]">
            <thead>
              <tr className="bg-[#050505] text-[8px] uppercase tracking-[0.2em] text-gray-500 font-bold border-b border-white/5">
                <th className="p-5 whitespace-nowrap">ID / Entidade</th>
                <th className="p-5 whitespace-nowrap">Nicho de Mercado</th>
                <th className="p-5 text-center whitespace-nowrap">Ativos Publicados</th>
                <th className="p-5 text-center whitespace-nowrap">Tráfego Agregado</th>
                <th className="p-5 text-center whitespace-nowrap">Ad Spend (Mídia)</th>
                <th className="p-5 text-center whitespace-nowrap">ROAS</th>
                <th className="p-5 text-right pr-8 whitespace-nowrap">Status da Operação</th>
              </tr>
            </thead>
            <tbody className="font-mono text-[10px] text-gray-300">
              {data.portfolioMatrix.length > 0 ? (
                data.portfolioMatrix.map((client, i) => (
                  <tr key={i} className="border-b border-white/5 hover:bg-white/5 transition-colors group cursor-default">
                    <td className="p-5 flex items-center gap-4">
                      <div className="w-8 h-8 rounded-md bg-[#121927] border border-white/10 flex items-center justify-center text-[9px] font-bold shadow-inner group-hover:border-[#d4af37]/30 transition-colors">
                        {client.id.split('-')[1] || "00"}
                      </div>
                      <span className="font-bold text-white text-xs font-sans tracking-wide group-hover:text-[#d4af37] transition-colors">{client.name}</span>
                    </td>
                    <td className="p-5 text-gray-500 font-sans text-[10px] font-bold tracking-widest uppercase">{client.niche}</td>
                    <td className="p-5 text-center text-white">{client.content}</td>
                    <td className="p-5 text-center font-bold text-blue-400">{client.views}</td>
                    <td className="p-5 text-center text-gray-400">{client.ads}</td>
                    <td className="p-5 text-center font-bold text-[#10B981] text-sm drop-shadow-[0_0_5px_rgba(16,185,129,0.3)]">{client.roas}</td>
                    <td className="p-5 text-right pr-8">
                      <span className={`inline-block px-3 py-1.5 rounded-md text-[8px] font-bold uppercase tracking-widest border shadow-inner ${
                        client.status === 'Scaling' ? 'bg-[#10B981]/10 text-[#10B981] border-[#10B981]/30' : 
                        client.status === 'Optimizing' ? 'bg-yellow-500/10 text-yellow-500 border-yellow-500/30' : 
                        'bg-blue-500/10 text-blue-400 border-blue-500/30'
                      }`}>
                        {client.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={7} className="p-16 text-center">
                    <div className="flex flex-col items-center justify-center gap-2">
                      <Activity size={24} className="text-gray-600 mb-2" />
                      <span className="font-sans text-sm font-bold text-gray-400">O Córtex está vazio.</span>
                      <span className="text-[10px] uppercase tracking-widest text-gray-600">Adicione clientes no Client Roster (System Config) para iniciar a telemetria.</span>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </motion.section>

    </motion.div>
  );
}

// =========================================================================
// WIDGET AUXILIAR: KPI CARD (Subcomponente Elegante)
// =========================================================================
function KPICard({ title, value, subtitle, icon, color }: { title: string, value: string, subtitle: string, icon: React.ReactNode, color: string }) {
  return (
    <motion.div 
      variants={{ hidden: { opacity: 0, y: 15 }, visible: { opacity: 1, y: 0 } }} 
      className="glass-panel p-5 md:p-6 rounded-2xl group relative overflow-hidden flex flex-col justify-between h-36"
    >
      {/* Luz de refração que acompanha o hover */}
      <div className={`absolute -right-10 -top-10 w-28 h-28 blur-[40px] opacity-0 group-hover:opacity-15 transition-opacity duration-500 bg-current ${color}`}></div>
      
      <div className="flex justify-between items-start relative z-10">
        <p className="font-montserrat text-[9px] uppercase tracking-[0.2em] text-gray-500 font-bold w-2/3 leading-relaxed group-hover:text-gray-400 transition-colors">{title}</p>
        <div className={`p-2.5 rounded-lg bg-black/60 border border-white/5 ${color} opacity-80 group-hover:opacity-100 group-hover:scale-110 transition-all shadow-inner`}>
          {icon}
        </div>
      </div>
      
      <div className="relative z-10 mt-auto">
        <div className={`font-mono text-3xl md:text-4xl font-bold tracking-tight mb-1 truncate drop-shadow-md transition-transform origin-left group-hover:scale-[1.02] ${color}`}>
          {value}
        </div>
        <div className="text-[8px] text-gray-600 font-mono uppercase tracking-widest truncate">
          {subtitle}
        </div>
      </div>
    </motion.div>
  );
}