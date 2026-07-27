"use client";

import { useState, useEffect } from "react";
import { motion, Variants, AnimatePresence } from "framer-motion";
import { 
  BrainCircuit, Activity, Calculator, Thermometer, 
  TrendingUp, TrendingDown, Clock, Zap, Target, 
  AlertOctagon, Play, Crosshair, BarChart2, Database,
  Lock, RefreshCw, ShieldAlert, Layers
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";
import { OrionAPI } from "@/lib/api";

// =========================================================================
// TIPAGEM DE DADOS PREDITIVOS (Mapeamento do Backend)
// =========================================================================
interface OracleMetrics {
  predicted_growth: string;
  fatigue_risk: string;
  best_format: string;
  audience_quality: string;
}

interface FatigueItem {
  id: string;
  format: string;
  status: string;
  forecast: string;
  recommendation: string;
  growth: number;
}

interface HeatmapPeriod {
  Manhã: number;
  Tarde: number;
  Noite: number;
}

interface OraclePayload {
  metrics: OracleMetrics;
  fatigue: FatigueItem[];
  heatmap: Record<string, HeatmapPeriod>;
}

export default function OracleQuantPage() {
  const { tenantInfo } = useTenant();

  // Estados de Máquina e Dados
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [oracleData, setOracleData] = useState<OraclePayload | null>(null);

  // Estados do Simulador Tático
  const [isSimulating, setIsSimulating] = useState(false);
  const [simResult, setSimResult] = useState<any>(null);
  const [simFormat, setSimFormat] = useState("Reels");
  const [simTrigger, setSimTrigger] = useState("Aversão à Perda");
  const [simTime, setSimTime] = useState("Noite");

  // =========================================================================
  // MOTOR DE CÁLCULO PREDITIVO (Fetch ao FastAPI)
  // =========================================================================
  const fetchOracleData = async () => {
    if (!tenantInfo) return;
    
    setIsLoading(true);
    setError(null);
    setOracleData(null);
    setSimResult(null);

    try {
      const payload = await OrionAPI.getOracle(tenantInfo.id);
      setOracleData(payload);
    } catch (err: any) {
      setError(err.message || "Anomalia no motor quântico.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchOracleData();
  }, [tenantInfo]);

  // =========================================================================
  // SIMULADOR INTERATIVO (Cruza escolhas com Dados Reais)
  // =========================================================================
  const runSimulation = () => {
    if (!oracleData) return;
    
    setIsSimulating(true);
    setSimResult(null);
    
    setTimeout(() => {
      // 1. Busca os dados reais do formato escolhido
      const formatStat = oracleData.fatigue.find(f => f.format.toLowerCase().includes(simFormat.toLowerCase()));
      const growth = formatStat ? formatStat.growth : 0;
      
      // 2. Calcula a "temperatura" média do horário escolhido em todos os dias
      const days = Object.keys(oracleData.heatmap);
      let totalHeat = 0;
      days.forEach(day => {
        // @ts-ignore
        totalHeat += oracleData.heatmap[day][simTime] || 5; 
      });
      const avgHeat = totalHeat / days.length; // 0 a 100

      // 3. Lógica de Veredito (Inteligência Tática)
      let verdict = "";
      let risk = "Alto";
      
      if (growth > 2 && avgHeat > 50) {
        verdict = `ALINHAMENTO PERFEITO. O formato ${simFormat} está em tração (+${growth.toFixed(1)}%) e o horário da ${simTime} apresenta alta permeabilidade térmica. O gatilho de ${simTrigger} maximizará a conversão. Autorizado.`;
        risk = "Baixo";
      } else if (growth <= 0 && avgHeat > 50) {
        verdict = `ALERTA DE FADIGA. O horário (${simTime}) é excelente, mas o formato ${simFormat} apresenta desgaste de ${growth.toFixed(1)}%. Troque o formato ou use um ângulo de ${simTrigger} extremamente agressivo para romper o padrão.`;
        risk = "Médio";
      } else if (growth > 2 && avgHeat <= 50) {
        verdict = `TRÁFEGO FRIO. O formato ${simFormat} é forte, mas o horário da ${simTime} tem baixa liquidez de atenção. O gatilho de ${simTrigger} pode não ser suficiente. Remarque a publicação.`;
        risk = "Médio";
      } else {
        verdict = `OPERAÇÃO NEGADA. Formato em saturação e janela temporal fria. Desperdiçar o gatilho de ${simTrigger} nestas condições destruirá o Alpha do perfil.`;
        risk = "Crítico";
      }

      setSimResult({
        projEngagement: growth > 0 ? `+${(growth * 1.5).toFixed(1)}%` : `${growth.toFixed(1)}%`,
        heatScore: `${avgHeat.toFixed(0)}/100`,
        fatigueRisk: risk,
        verdict: verdict
      });
      
      setIsSimulating(false);
    }, 1500); // Simulando o tempo de cálculo da IA
  };

  // =========================================================================
  // COREOGRAFIA (Framer Motion)
  // =========================================================================
  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
  };
  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  // =========================================================================
  // BARREIRAS DE ACESSO (Contexto, Skeletons e Erros)
  // =========================================================================
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-[#a855f7]/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">ORÁCULO EM REPOUSO</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          O motor de machine learning requer um Alvo. Selecione um Lead na barra superior para iniciar o cálculo de probabilidades e fadiga de formatos.
        </p>
      </div>
    );
  }

  if (isLoading || !oracleData) {
    return (
      <div className="flex flex-col gap-6 animate-pulse w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="w-64 h-12 bg-white/5 rounded-lg"></div>
          <div className="w-48 h-10 bg-white/5 rounded-lg"></div>
        </div>
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-7 h-96 bg-[#a855f7]/5 rounded-2xl border border-[#a855f7]/10 animate-shimmer relative overflow-hidden"></div>
          <div className="xl:col-span-5 h-96 bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <div className="h-64 bg-white/5 rounded-2xl animate-shimmer"></div>
          <div className="h-64 bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center glass-panel rounded-2xl border-dashed border-red-500/30 m-4 p-10">
        <ShieldAlert size={48} className="text-red-500 mb-6" />
        <h2 className="font-abhaya text-3xl text-white mb-2 tracking-widest">FALHA DE REGRESSÃO</h2>
        <p className="font-mono text-[10px] uppercase tracking-widest text-gray-400 mb-8 max-w-md">{error}</p>
        <button onClick={fetchOracleData} className="px-6 py-3 bg-[#a855f7]/10 text-[#a855f7] border border-[#a855f7]/30 text-[10px] font-bold uppercase tracking-widest rounded-lg hover:bg-[#a855f7] hover:text-white transition-all flex items-center gap-2">
          <RefreshCw size={14} /> Recalibrar Modelo
        </button>
      </div>
    );
  }

  // Divisão dos dados de fadiga (Alpha vs Saturados)
  const alphaSignals = oracleData.fatigue.filter(f => f.growth >= 0).sort((a, b) => b.growth - a.growth);
  const saturationIndex = oracleData.fatigue.filter(f => f.growth < 0).sort((a, b) => a.growth - b.growth);

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6">
      
      {/* =====================================================================
          1. HEADER TÁTICO & KPI's PREDITIVOS
          ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-[#a855f7] rounded-full animate-pulse shadow-[0_0_8px_#a855f7]"></div>
            <span className="font-mono text-[9px] text-[#a855f7] uppercase tracking-widest font-bold">
              Pilar 04 • Inteligência & Predição (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            O <span className="text-[#a855f7] drop-shadow-[0_0_15px_rgba(168,85,247,0.3)]">Oráculo</span>
          </h1>
        </div>

        <div className="flex items-center gap-4">
          {/* HUD de Saúde Global da Audiência */}
          <div className="flex items-center gap-4 bg-[#0a0a0a] p-3 px-5 rounded-xl border border-white/5 shadow-inner">
            <div className="flex flex-col">
              <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Previsão 30D</span>
              <span className="text-sm font-mono text-white font-bold">{oracleData.metrics.predicted_growth}</span>
            </div>
            <div className="w-px h-6 bg-white/10"></div>
            <div className="flex flex-col">
              <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Temperatura</span>
              <span className={`text-[10px] font-mono font-bold uppercase tracking-widest mt-0.5 ${
                oracleData.metrics.audience_quality === 'Fria/Estagnada' ? 'text-red-400' : 
                oracleData.metrics.audience_quality === 'Em Escala' ? 'text-[#10B981]' : 'text-yellow-400'
              }`}>
                {oracleData.metrics.audience_quality}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* =====================================================================
          2. O SIMULADOR TÁTICO & MAPA DE CALOR
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">
        
        {/* Simulador Preditivo */}
        <motion.div variants={itemVariants} className="xl:col-span-7 glass-panel border border-[#a855f7]/20 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.4)] flex flex-col relative overflow-hidden group hover:border-[#a855f7]/40 transition-colors">
          <div className="absolute -right-20 -top-20 w-64 h-64 bg-[#a855f7]/10 rounded-full blur-[80px] pointer-events-none group-hover:bg-[#a855f7]/15 transition-colors duration-700"></div>
          
          <div className="p-6 md:p-8 border-b border-white/5 flex items-center justify-between relative z-10">
            <h2 className="text-[11px] text-[#a855f7] uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <Calculator size={16} /> Preditor de Desempenho (Monte Carlo)
            </h2>
            <span className="text-[8px] bg-white/5 text-gray-400 border border-white/10 px-2.5 py-1 rounded font-mono shadow-inner">V 2.0 Ativa</span>
          </div>

          <div className="p-6 md:p-8 flex flex-col gap-6 flex-1 bg-black/10 z-10">
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="flex flex-col gap-1.5">
                <span className="text-[9px] text-gray-400 uppercase tracking-widest font-bold">Formato Visual</span>
                <select value={simFormat} onChange={(e) => setSimFormat(e.target.value)} className="bg-[#050505] text-[10px] text-white border border-white/10 rounded-xl px-4 py-3 outline-none font-bold uppercase tracking-wider cursor-pointer hover:border-[#a855f7]/50 focus:border-[#a855f7] transition-colors shadow-inner appearance-none">
                  {oracleData.fatigue.map((f, i) => (
                    <option key={i} value={f.format}>{f.format}</option>
                  ))}
                </select>
              </div>
              
              <div className="flex flex-col gap-1.5">
                <span className="text-[9px] text-gray-400 uppercase tracking-widest font-bold">Gatilho Primário</span>
                <select value={simTrigger} onChange={(e) => setSimTrigger(e.target.value)} className="bg-[#050505] text-[10px] text-white border border-white/10 rounded-xl px-4 py-3 outline-none font-bold uppercase tracking-wider cursor-pointer hover:border-[#a855f7]/50 focus:border-[#a855f7] transition-colors shadow-inner appearance-none">
                  <option value="Aversão à Perda">Aversão à Perda (Medo)</option>
                  <option value="Status e Ganância">Status / Ganância</option>
                  <option value="Pertencimento">Pertencimento (Tribo)</option>
                  <option value="Prova Social">Prova Social Absoluta</option>
                </select>
              </div>
              
              <div className="flex flex-col gap-1.5">
                <span className="text-[9px] text-gray-400 uppercase tracking-widest font-bold">Janela de Impacto</span>
                <select value={simTime} onChange={(e) => setSimTime(e.target.value)} className="bg-[#050505] text-[10px] text-white border border-white/10 rounded-xl px-4 py-3 outline-none font-bold uppercase tracking-wider cursor-pointer hover:border-[#a855f7]/50 focus:border-[#a855f7] transition-colors shadow-inner appearance-none">
                  <option value="Manhã">Manhã (Lógica/Rotina)</option>
                  <option value="Tarde">Tarde (Fadiga)</option>
                  <option value="Noite">Noite (Vulnerabilidade)</option>
                </select>
              </div>
            </div>

            <button 
              onClick={runSimulation}
              disabled={isSimulating}
              className="w-full py-4.5 bg-[#a855f7]/10 text-[#a855f7] border border-[#a855f7]/30 hover:bg-[#a855f7] hover:text-black font-bold text-[10px] uppercase tracking-[0.2em] transition-all rounded-xl shadow-[0_0_20px_rgba(168,85,247,0.15)] flex items-center justify-center gap-3 disabled:opacity-50 group relative overflow-hidden"
            >
              {!isSimulating && <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>}
              {isSimulating ? (
                <><Activity size={16} className="animate-spin" /> Mapeando Probabilidades...</>
              ) : (
                <><BrainCircuit size={16} className="group-hover:scale-110 transition-transform" /> Executar Simulação Tática</>
              )}
            </button>

            {/* O Veredito do Simulador */}
            <div className="mt-2 min-h-[140px] flex flex-col justify-end">
              {!simResult && !isSimulating && (
                <div className="h-full border border-dashed border-white/10 rounded-2xl flex items-center justify-center text-[10px] font-mono text-gray-600 uppercase tracking-widest bg-[#050505]/50">
                  Aguardando Parâmetros para Projeção...
                </div>
              )}
              
              {isSimulating && (
                <div className="h-full border border-[#a855f7]/20 rounded-2xl flex items-center justify-center bg-[#a855f7]/5 shadow-inner">
                  <div className="flex items-center gap-3 text-[#a855f7] font-mono text-[10px] uppercase tracking-widest">
                    <BarChart2 size={16} className="animate-pulse" /> Processando Algoritmo...
                  </div>
                </div>
              )}
              
              {simResult && !isSimulating && (
                <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="bg-[#0a0a0a] border border-[#a855f7]/30 p-5 rounded-2xl shadow-[inset_0_0_20px_rgba(168,85,247,0.05)] flex flex-col gap-4">
                  <div className="flex justify-between items-center pb-3 border-b border-white/5">
                    
                    <div className="flex flex-col">
                      <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Tração Estimada</span>
                      <span className="text-xl font-mono font-bold text-white drop-shadow-md">{simResult.projEngagement}</span>
                    </div>
                    
                    <div className="w-px h-8 bg-white/10"></div>
                    
                    <div className="flex flex-col items-center">
                      <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Heat Score (Liquidez)</span>
                      <span className={`text-xl font-mono font-bold ${parseInt(simResult.heatScore) > 50 ? 'text-[#10B981]' : 'text-orange-400'}`}>
                        {simResult.heatScore}
                      </span>
                    </div>
                    
                    <div className="w-px h-8 bg-white/10"></div>
                    
                    <div className="flex flex-col items-end">
                      <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Risco da Operação</span>
                      <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border mt-1 shadow-inner ${
                        simResult.fatigueRisk === 'Baixo' ? 'text-[#10B981] bg-[#10B981]/10 border-[#10B981]/30' :
                        simResult.fatigueRisk === 'Médio' ? 'text-yellow-500 bg-yellow-500/10 border-yellow-500/30' :
                        'text-red-500 bg-red-500/10 border-red-500/30'
                      }`}>
                        {simResult.fatigueRisk}
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex items-start gap-3 bg-[#121927] p-4 rounded-xl border border-white/5">
                    <Crosshair size={14} className={simResult.fatigueRisk === 'Baixo' ? 'text-[#10B981] shrink-0 mt-0.5' : simResult.fatigueRisk === 'Médio' ? 'text-yellow-500 shrink-0 mt-0.5' : 'text-red-500 shrink-0 mt-0.5'} />
                    <span className="text-[10px] font-mono text-gray-300 leading-relaxed uppercase tracking-widest">
                      <strong className="text-white block mb-1">Decisão Estratégica:</strong> {simResult.verdict}
                    </span>
                  </div>
                </motion.div>
              )}
            </div>
          </div>
        </motion.div>

        {/* Heatmap de Vulnerabilidade Cronológica (Matriz Real) */}
        <motion.div variants={itemVariants} className="xl:col-span-5 glass-panel border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden">
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex justify-between items-center z-10">
            <h2 className="text-[11px] text-white uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <Thermometer size={16} className="text-red-500" /> Matriz Termal de Audiência
            </h2>
          </div>
          
          <div className="p-6 md:p-8 flex flex-col flex-1 bg-black/40 overflow-y-auto custom-scrollbar z-10">
            <p className="text-[10px] text-gray-500 font-mono leading-relaxed mb-6 uppercase tracking-widest">
              Identificação de janelas onde a barreira psicológica é menor. Cores mais quentes = Maior vulnerabilidade para conversão.
            </p>

            {/* A Tabela de Calor (Heatmap) */}
            <div className="w-full border border-white/5 rounded-xl overflow-hidden shadow-inner">
              <div className="grid grid-cols-4 bg-[#050505] border-b border-white/5">
                <div className="p-3 text-[8px] font-bold uppercase tracking-widest text-gray-600 text-center border-r border-white/5">Dia</div>
                <div className="p-3 text-[8px] font-bold uppercase tracking-widest text-gray-400 text-center border-r border-white/5">Manhã</div>
                <div className="p-3 text-[8px] font-bold uppercase tracking-widest text-gray-400 text-center border-r border-white/5">Tarde</div>
                <div className="p-3 text-[8px] font-bold uppercase tracking-widest text-gray-400 text-center">Noite</div>
              </div>
              
              {["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"].map((dia, idx) => {
                const dayData = oracleData.heatmap[dia] || { Manhã: 5, Tarde: 5, Noite: 5 };
                return (
                  <div key={dia} className={`grid grid-cols-4 ${idx !== 6 ? 'border-b border-white/5' : ''}`}>
                    <div className="p-3 bg-[#0a0a0a] flex items-center justify-center text-[10px] font-bold text-white uppercase tracking-widest border-r border-white/5">
                      {dia}
                    </div>
                    {/* Renderização das Células Termicas baseada no Valor Real */}
                    {['Manhã', 'Tarde', 'Noite'].map((periodo) => {
                      // @ts-ignore
                      const val = dayData[periodo];
                      // Lógica de cor baseada no calor (0-100)
                      let bgColor = 'bg-blue-500/10';
                      let textColor = 'text-blue-400';
                      if (val > 75) { bgColor = 'bg-red-500'; textColor = 'text-white font-bold shadow-[0_0_10px_#ef4444]'; }
                      else if (val > 50) { bgColor = 'bg-orange-500/80'; textColor = 'text-white font-bold'; }
                      else if (val > 25) { bgColor = 'bg-yellow-500/40'; textColor = 'text-yellow-200'; }

                      return (
                        <div key={periodo} className="p-1 border-r border-white/5 last:border-0 relative group/cell">
                          <div className={`w-full h-10 rounded-lg flex items-center justify-center text-[10px] font-mono transition-colors cursor-crosshair ${bgColor} ${textColor}`}>
                            {val.toFixed(0)}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                );
              })}
            </div>
          </div>
        </motion.div>

      </section>

      {/* =====================================================================
          3. O RADAR DE FORMATOS (DADOS VIVOS DA IA)
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-2 gap-6 items-stretch">
        
        {/* Alpha Signals (Crescimento Positivo) */}
        <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.5)] overflow-hidden flex flex-col relative group">
          <div className="absolute top-0 right-0 w-32 h-32 bg-[#10B981]/5 rounded-full blur-[40px] pointer-events-none group-hover:bg-[#10B981]/10 transition-colors"></div>
          <div className="p-6 md:p-8 border-b border-[#10B981]/10 bg-[#0a0a0a] flex items-center justify-between relative z-10">
            <h2 className="text-[11px] text-[#10B981] uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <TrendingUp size={16} /> Alpha Signals (Formatos Vencedores)
            </h2>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar bg-black/40 relative z-10">
            {alphaSignals.length > 0 ? (
              <div className="flex flex-col gap-4">
                {alphaSignals.map((signal, i) => (
                  <div key={i} className="flex flex-col gap-3 p-5 bg-[#121927]/80 backdrop-blur-md border border-white/5 rounded-2xl shadow-sm hover:border-[#10B981]/30 transition-colors">
                    <div className="flex justify-between items-start">
                      <div className="flex flex-col">
                        <span className="text-[11px] font-bold text-white uppercase tracking-widest">{signal.format}</span>
                        <span className="text-[9px] text-gray-500 font-mono uppercase mt-1 flex items-center gap-1.5">
                          <Play size={10} className="text-[#10B981]"/> Status: {signal.status}
                        </span>
                      </div>
                      <div className="flex flex-col items-end gap-1.5">
                        <span className="text-[11px] font-mono font-bold text-black bg-[#10B981] px-2.5 py-0.5 rounded shadow-[0_0_10px_rgba(16,185,129,0.3)]">
                          Tração: +{signal.growth.toFixed(1)}%
                        </span>
                      </div>
                    </div>
                    <div className="mt-2 pt-3 border-t border-white/5 flex items-start gap-2">
                      <Zap size={12} className="text-yellow-500 shrink-0 mt-0.5" />
                      <span className="text-[10px] text-gray-300 font-mono leading-relaxed">
                        <strong className="text-white block mb-0.5 uppercase tracking-widest text-[8px]">Diretriz Estratégica:</strong>
                        {signal.recommendation}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-center py-10 opacity-50">
                <BrainCircuit size={32} className="text-gray-600 mb-3" />
                <span className="text-[10px] font-mono text-gray-500 uppercase tracking-widest max-w-xs leading-relaxed">Nenhum formato apresentou tração positiva contínua nos últimos 30 dias.</span>
              </div>
            )}
          </div>
        </motion.div>

        {/* Saturation Index (Fadiga) */}
        <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl shadow-[0_20px_50px_rgba(0,0,0,0.5)] overflow-hidden flex flex-col relative group">
          <div className="absolute top-0 left-0 w-1 h-full bg-red-500 shadow-[0_0_15px_#EF4444] opacity-50 group-hover:opacity-100 transition-opacity z-10"></div>
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex items-center justify-between relative z-10">
            <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
              <TrendingDown size={16} className="text-gray-500" /> Índice de Saturação (Dead Formats)
            </h2>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar bg-black/40 relative z-10">
            {saturationIndex.length > 0 ? (
              <div className="flex flex-col gap-4">
                {saturationIndex.map((dead, i) => (
                  <div key={i} className="flex flex-col gap-3 p-5 bg-[#050505] border border-white/5 rounded-2xl shadow-inner opacity-90 hover:opacity-100 hover:border-red-500/20 transition-all">
                    <div className="flex justify-between items-center">
                      <span className="text-[11px] font-bold text-gray-400 uppercase tracking-widest line-through decoration-red-500/50">{dead.format}</span>
                      <span className="text-[10px] font-mono font-bold text-red-400 bg-red-500/10 px-2.5 py-0.5 rounded border border-red-500/20 shadow-inner">
                        Queda: {dead.growth.toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between items-end mt-2">
                      <span className="text-[9px] text-red-400 uppercase tracking-widest font-bold flex items-center gap-1.5"><AlertOctagon size={10}/> {dead.status}</span>
                      <span className="text-[9px] text-gray-500 font-mono bg-[#121927] px-2.5 py-1.5 rounded border border-gray-800 uppercase tracking-widest shadow-inner max-w-[60%] text-right leading-relaxed">
                        {dead.recommendation}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
               <div className="h-full flex flex-col items-center justify-center text-center py-10 opacity-50">
                <Layers size={32} className="text-gray-600 mb-3" />
                <span className="text-[10px] font-mono text-gray-500 uppercase tracking-widest max-w-xs leading-relaxed">Nenhum formato entrou em fadiga algorítmica no período analisado.</span>
              </div>
            )}
          </div>
        </motion.div>

      </section>
    </motion.div>
  );
}