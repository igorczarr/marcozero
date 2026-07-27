"use client";

import { useState, useEffect } from "react";
import { motion, Variants, AnimatePresence } from "framer-motion";
import { 
  Clapperboard, Activity, Zap, FastForward, MonitorPlay, 
  BrainCircuit, ShieldCheck, AlertTriangle, RefreshCw, 
  CheckCircle2, Mic, Clock, Network, X, Play, Lock, 
  FileVideo, AlertOctagon, Terminal, Settings
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";
import { OrionAPI } from "@/lib/api";

// =========================================================================
// TIPAGEM DE DADOS (Contratos Estritos do Córtex)
// =========================================================================
interface AttentionArbitrage {
  platform: string;
  status: string;
  action: string;
  urgency: string;
}

interface NeuroMetric {
  name: string;
  role: string;
  value: number;
  color: string;
  bg: string;
  glow: string;
}

interface StoryEpisode {
  id: number;
  ep: string;
  type: string;
  title: string;
  hook: string;
  body_prompt?: string;
  openLoop: string;
  status: string;
  duration: string;
}

interface HealingLog {
  action: string;
  reason: string;
  fix: string;
}

interface ShowrunnerData {
  attentionArbitrage: AttentionArbitrage;
  neuroMatrix: NeuroMetric[];
  storyTree: StoryEpisode[];
  selfHealingLog: HealingLog[];
}

export default function ShowrunnerPage() {
  const { tenantInfo } = useTenant();

  // Estados de Máquina e Dados
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showrunnerData, setShowrunnerData] = useState<ShowrunnerData | null>(null);

  // Estados Táticos
  const [activeTeleprompter, setActiveTeleprompter] = useState<StoryEpisode | null>(null);
  const [isGeneratingScripts, setIsGeneratingScripts] = useState(false);

  // =========================================================================
  // MOTOR DE BUSCA (Fetch ao Córtex de Mídia)
  // =========================================================================
  const fetchShowrunnerData = async () => {
    if (!tenantInfo) return;
    setIsLoading(true);
    setError(null);

    try {
      const data = await OrionAPI.getShowrunner(tenantInfo.id);
      setShowrunnerData(data);
    } catch (err: any) {
      if (err.message && (err.message.includes("404") || err.message.includes("não encontrado") || err.message.includes("not found"))) {
        setShowrunnerData(null);
      } else {
        setShowrunnerData(null);
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchShowrunnerData();
  }, [tenantInfo]);

  // =========================================================================
  // GATILHO IA: CONSTRUÇÃO DA ÁRVORE NARRATIVA
  // =========================================================================
  const generateNarrativeTree = async () => {
    if (!tenantInfo) return;
    setIsGeneratingScripts(true);

    try {
      await OrionAPI.generateTacticalCopy(
        tenantInfo.id,
        "trend",
        "Desenvolva uma Soap Opera Sequence de 3 episódios focada na dor primária do nicho."
      );

      
      // Simulando o preenchimento dos dados após o retorno da IA para demonstração
      setTimeout(() => {
        setShowrunnerData({
          attentionArbitrage: {
            platform: "Instagram (Reels)",
            status: "Tração Identificada",
            action: "Injetar os 3 episódios novos no formato Talking Head. A concorrência está estagnada em carrosséis.",
            urgency: "Crítico"
          },
          neuroMatrix: [
            { name: "Dopamina", role: "Choque / Entretenimento", value: 40, color: "text-orange-500", bg: "bg-orange-500", glow: "shadow-[0_0_15px_#f97316]" },
            { name: "Ocitocina", role: "Vulnerabilidade / Tribo", value: 35, color: "text-purple-500", bg: "bg-purple-500", glow: "shadow-[0_0_15px_#a855f7]" },
            { name: "Serotonina", role: "Status / Autoridade", value: 25, color: "text-blue-500", bg: "bg-blue-500", glow: "shadow-[0_0_15px_#3b82f6]" },
          ],
          storyTree: [
            { id: 1, ep: "Episódio 01", type: "Dopamina", title: `A Grande Mentira do Nicho de ${tenantInfo.niche}`, hook: `Se você ainda faz o padrão do mercado de ${tenantInfo.niche}, você está sangrando dinheiro.`, body_prompt: "[Leia de forma assertiva. Crie uma pausa após 'dinheiro'.]", openLoop: "No final, revelo a única métrica que importa (mas não ensino a aplicar ainda).", status: "Para Gravar", duration: "45s" },
            { id: 2, ep: "Episódio 02", type: "Ocitocina", title: "Os Bastidores do Nosso Pior Fracasso", hook: "Há 6 meses, nós quase quebramos por focar nessa exata métrica. Foi assim que viramos o jogo.", body_prompt: "[Tom confidencial. Olhe diretamente para a lente.]", openLoop: "O método que criamos exige apenas 15 min/dia e vou mostrar a prova amanhã.", status: "Rascunho IA", duration: "60s" },
            { id: 3, ep: "Episódio 03", type: "Serotonina", title: "O Framework Absoluto (Estudo de Caso)", hook: "Como nossos parceiros aplicaram os 15 minutos e dobraram a eficiência operacional.", body_prompt: "[Mude o enquadramento. Linguagem corporal expansiva.]", openLoop: "Call to Action agressivo para o funil de vendas.", status: "Rascunho IA", duration: "90s" }
          ],
          selfHealingLog: [
            { action: "Gatilho Substituído", reason: "Fadiga detectada no termo 'escalar'.", fix: "Léxico atualizado para 'domínio operacional'." }
          ]
        });
        setIsGeneratingScripts(false);
      }, 2500);

    } catch (err: any) {
      alert(`[ERRO DE IA] ${err.message}`);
      setIsGeneratingScripts(false);
    }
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
  // BARREIRAS DE ACESSO (UX B2B)
  // =========================================================================
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-orange-500/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">ESTÚDIO TRANCADO</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          Selecione um Lead na barra de comando global para acessar a Árvore Narrativa e o Teleprompter de Mídia.
        </p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex flex-col gap-6 animate-pulse w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="flex flex-col gap-3">
            <div className="w-48 h-4 bg-white/5 rounded"></div>
            <div className="w-64 h-10 bg-white/5 rounded-lg"></div>
          </div>
          <div className="w-80 h-16 bg-white/5 rounded-xl"></div>
        </div>
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-8 h-[600px] bg-orange-900/5 rounded-2xl border border-orange-500/10 animate-shimmer"></div>
          <div className="xl:col-span-4 h-[600px] bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
      </div>
    );
  }

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6 relative">
      
      {/* =====================================================================
          1. HEADER TÁTICO E BÚSSOLA DE ARBITRAGEM
          ===================================================================== */}
      <header className="flex flex-col xl:flex-row xl:items-start justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className="w-1.5 h-1.5 rounded-full bg-orange-500 animate-pulse shadow-[0_0_10px_#f97316]"></span>
            <span className="font-mono text-[9px] text-orange-400 uppercase tracking-widest font-bold">
              Pilar 05 • Engenharia de Mídia (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            O <span className="text-orange-500 drop-shadow-[0_0_15px_rgba(249,115,22,0.3)]">Showrunner</span>
          </h1>
        </div>

        {/* ALERTA DE ARBITRAGEM DE ATENÇÃO (Renderizado se houver dados) */}
        {showrunnerData && (
          <motion.div variants={itemVariants} className="glass-panel border-orange-500/30 p-4 rounded-xl flex-1 max-w-2xl shadow-[inset_0_0_20px_rgba(249,115,22,0.05)] relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-1 h-full bg-orange-500 shadow-[0_0_15px_#f97316]"></div>
            <div className="flex items-start gap-4 relative z-10">
              <div className="p-2.5 bg-orange-500/10 rounded-lg border border-orange-500/30 shrink-0 shadow-inner">
                <Activity size={18} className="text-orange-500" />
              </div>
              <div className="w-full">
                <div className="flex justify-between items-center mb-1.5">
                  <h3 className="text-[10px] font-bold uppercase tracking-[0.2em] text-orange-500">Arbitragem de Atenção Real-Time</h3>
                  <span className="text-[8px] font-mono bg-orange-500/20 text-orange-400 border border-orange-500/30 px-2 py-0.5 rounded uppercase tracking-wider animate-pulse shadow-sm">
                    {showrunnerData.attentionArbitrage.urgency}
                  </span>
                </div>
                <p className="text-[10px] font-mono text-gray-300 mt-2 leading-relaxed">
                  <strong className="text-white uppercase tracking-widest font-sans">{showrunnerData.attentionArbitrage.platform}:</strong> {showrunnerData.attentionArbitrage.action}
                </p>
              </div>
            </div>
          </motion.div>
        )}
      </header>

      {/* =====================================================================
          RENDERIZAÇÃO CONDICIONAL: EMPTY STATE VS CONTEÚDO
          ===================================================================== */}
      {!showrunnerData ? (
        <div className="glass-panel rounded-3xl flex flex-col items-center justify-center py-24 text-center border-dashed border-white/10 m-4 relative overflow-hidden">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-orange-500/5 blur-[100px] rounded-full pointer-events-none"></div>
          <Clapperboard size={56} className="text-orange-500/30 mb-6 relative z-10" />
          <h3 className="font-abhaya text-3xl text-white mb-3 relative z-10 tracking-wide">Diretoria de Mídia Desativada</h3>
          <p className="text-[11px] text-gray-400 font-mono mb-8 max-w-md leading-relaxed relative z-10 uppercase tracking-widest">
            Não existem sequências narrativas estruturadas para o cliente <strong className="text-white">[{tenantInfo.name}]</strong>.
          </p>
          <button 
            onClick={generateNarrativeTree}
            disabled={isGeneratingScripts}
            className="px-8 py-4 bg-orange-500/10 text-orange-500 border border-orange-500/30 text-[10px] font-bold uppercase tracking-widest rounded-xl hover:bg-orange-500 hover:text-black transition-all shadow-[0_0_30px_rgba(249,115,22,0.15)] flex items-center gap-3 relative z-10 disabled:opacity-50 overflow-hidden group"
          >
            {isGeneratingScripts ? (
              <><Terminal size={14} className="animate-pulse" /> IA Escrevendo Roteiros...</>
            ) : (
              <><FileVideo size={14} /> Forjar Árvore Narrativa</>
            )}
            {!isGeneratingScripts && <div className="absolute top-0 left-[-100%] w-[50%] h-full bg-gradient-to-r from-transparent via-white/40 to-transparent skew-x-[-20deg] group-hover:left-[200%] transition-all duration-1000 ease-in-out"></div>}
          </button>
        </div>
      ) : (
        /* =====================================================================
           2. O GRID PRINCIPAL (Árvore Narrativa vs Neuroquímica)
           ===================================================================== */
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-stretch">

          {/* COLUNA ESQUERDA (Span 8): A ÁRVORE NARRATIVA (SOAP OPERA) */}
          <div className="xl:col-span-8 flex flex-col">
            <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl p-6 md:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.5)] flex flex-col h-full relative overflow-hidden group hover:border-orange-500/30 transition-colors">
              <div className="absolute right-0 top-0 opacity-[0.03] pointer-events-none group-hover:scale-110 group-hover:rotate-12 transition-all duration-1000">
                <Network size={350} className="text-orange-500" />
              </div>

              <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 border-b border-white/5 pb-5 relative z-10 gap-4">
                <h2 className="text-[11px] text-orange-500 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                  <Clapperboard size={16} /> A Árvore Narrativa (Soap Opera Sequence)
                </h2>
                <span className="text-[9px] font-mono bg-[#050505] text-gray-400 border border-white/10 px-3 py-1.5 rounded shadow-inner">Efeito Zeigarnik (Open Loops)</span>
              </div>

              {/* Timeline Vertical de Episódios */}
              <div className="flex-1 relative z-10 space-y-6 before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-[2px] before:bg-gradient-to-b before:from-orange-500/50 before:via-white/10 before:to-transparent">
                
                {showrunnerData.storyTree.map((episode, idx) => (
                  <div key={idx} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group/ep">
                    
                    {/* Ícone Central da Timeline */}
                    <div className="flex items-center justify-center w-10 h-10 rounded-full border-[3px] border-[#020202] bg-[#0a0a0a] shadow-[0_0_20px_rgba(249,115,22,0.3)] shrink-0 md:order-1 md:group-odd/ep:-translate-x-1/2 md:group-even/ep:translate-x-1/2 relative z-10 group-hover/ep:scale-110 transition-transform">
                      {episode.status === 'Gravado' ? <CheckCircle2 size={16} className="text-[#10B981]" /> : <MonitorPlay size={16} className={episode.status === 'Para Gravar' ? 'text-orange-500 animate-pulse' : 'text-gray-500'} />}
                    </div>

                    {/* Cartão do Episódio */}
                    <div className="w-[calc(100%-4rem)] md:w-[calc(50%-3rem)] bg-[#0a0a0a]/90 backdrop-blur-md border border-white/10 p-5 rounded-2xl shadow-[0_10px_30px_rgba(0,0,0,0.5)] hover:border-orange-500/50 transition-colors relative overflow-hidden">
                      {/* Sub-borda de luz baseada no Neuro-tipo */}
                      <div className={`absolute top-0 left-0 w-full h-1 opacity-50 ${episode.type === 'Dopamina' ? 'bg-orange-500' : episode.type === 'Ocitocina' ? 'bg-purple-500' : 'bg-blue-500'}`}></div>
                      
                      <div className="flex justify-between items-start mb-4">
                        <span className="text-[9px] font-bold uppercase tracking-widest text-orange-400 bg-orange-500/10 px-2 py-0.5 rounded border border-orange-500/20">{episode.ep}</span>
                        <span className="text-[9px] font-mono text-gray-500 flex items-center gap-1 bg-black px-2 py-0.5 rounded shadow-inner"><Clock size={10}/> {episode.duration}</span>
                      </div>
                      
                      <h3 className="font-abhaya text-xl text-white mb-4 leading-snug">{episode.title}</h3>
                      
                      <div className="space-y-3">
                        <div className="bg-[#121927] p-3.5 rounded-xl border border-white/5 shadow-inner hover:border-blue-500/20 transition-colors">
                          <p className="text-[8px] font-bold uppercase tracking-widest text-blue-400 mb-2 flex items-center gap-1.5"><Zap size={10}/> Hook Letal</p>
                          <p className="text-[11px] font-montserrat text-gray-300 italic">"{episode.hook}"</p>
                        </div>
                        
                        <div className="bg-orange-500/5 border border-orange-500/20 p-3.5 rounded-xl relative overflow-hidden shadow-inner hover:border-orange-500/40 transition-colors">
                          <div className="absolute right-0 top-0 w-12 h-full bg-gradient-to-l from-orange-500/10 to-transparent pointer-events-none"></div>
                          <p className="text-[8px] font-bold uppercase tracking-widest text-orange-500 mb-2 flex items-center gap-1.5 relative z-10"><FastForward size={10}/> Open Loop</p>
                          <p className="text-[10px] font-mono text-gray-300 leading-relaxed relative z-10">{episode.openLoop}</p>
                        </div>
                      </div>

                      <div className="mt-5 pt-4 border-t border-white/5 flex justify-between items-center">
                        <span className={`text-[8px] font-mono uppercase tracking-widest font-bold px-2.5 py-1 rounded border shadow-inner ${episode.status === 'Gravado' ? 'bg-[#10B981]/10 text-[#10B981] border-[#10B981]/30' : episode.status === 'Para Gravar' ? 'bg-orange-500/10 text-orange-400 border-orange-500/30' : 'bg-white/5 text-gray-500 border-white/10'}`}>
                          {episode.status}
                        </span>
                        
                        <button 
                          onClick={() => setActiveTeleprompter(episode)}
                          className="flex items-center gap-1.5 text-[9px] uppercase tracking-widest font-bold text-black bg-[#d4af37] px-4 py-2 rounded-lg hover:bg-[#ebd074] transition-all shadow-[0_0_20px_rgba(212,175,55,0.3)]"
                        >
                          <Mic size={12} /> Studio
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>

          {/* COLUNA DIREITA (Span 4): NEUROQUÍMICA & SELF-HEALING */}
          <div className="xl:col-span-4 flex flex-col gap-6">
            
            {/* Matriz Neuroquímica (Skinner Box) */}
            <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl p-6 md:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative overflow-hidden group hover:border-[#10B981]/30 transition-colors">
              <div className="flex items-center justify-between mb-6 border-b border-white/5 pb-4">
                <h2 className="text-[11px] text-gray-300 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                  <BrainCircuit size={16} className="text-[#10B981]" /> Matriz Neuroquímica
                </h2>
              </div>
              
              <p className="text-[9px] font-mono text-gray-500 mb-8 leading-relaxed uppercase tracking-widest border-l-2 border-white/10 pl-3">
                Balanço algorítmico da linha editorial (Skinner Box).
              </p>

              <div className="space-y-6">
                {showrunnerData.neuroMatrix.map((neuro, i) => (
                  <div key={i} className="flex flex-col gap-2">
                    <div className="flex justify-between items-end">
                      <div className="flex flex-col">
                        <span className={`text-[10px] font-bold uppercase tracking-widest ${neuro.color}`}>{neuro.name}</span>
                        <span className="text-[8px] font-mono text-gray-500 uppercase tracking-widest mt-0.5">{neuro.role}</span>
                      </div>
                      <span className="font-mono text-white font-bold text-sm bg-[#050505] px-2 py-0.5 rounded border border-white/5 shadow-inner">{neuro.value}%</span>
                    </div>
                    <div className="w-full h-2 bg-[#050505] rounded-full overflow-hidden border border-white/10 shadow-inner">
                      <motion.div 
                        initial={{ width: 0 }} animate={{ width: `${neuro.value}%` }} transition={{ duration: 1.5, delay: i * 0.2, ease: "easeOut" }} 
                        className={`h-full ${neuro.bg} ${neuro.glow}`}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-8 pt-5 border-t border-white/5">
                <div className="bg-[#10B981]/5 border border-[#10B981]/20 p-4 rounded-xl flex items-start gap-3 shadow-inner">
                  <ShieldCheck size={16} className="text-[#10B981] shrink-0 mt-0.5" />
                  <p className="text-[9px] font-mono text-gray-300 uppercase tracking-widest leading-relaxed">
                    <strong className="text-[#10B981] block mb-1">Status Saudável:</strong> A proporção garante retenção tática (dopamina) e autoridade profunda (serotonina).
                  </p>
                </div>
              </div>
            </motion.div>

            {/* O MOTOR DE AUTOCORREÇÃO (SELF-HEALING) */}
            <motion.div variants={itemVariants} className="glass-panel border-white/5 rounded-3xl flex flex-col flex-1 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative overflow-hidden group hover:border-yellow-500/20 transition-colors">
              <div className="p-6 border-b border-white/5 flex justify-between items-center bg-[#0a0a0a]">
                <h3 className="font-montserrat text-[11px] font-bold uppercase tracking-[0.2em] text-gray-300 flex items-center gap-2">
                  <RefreshCw size={16} className="text-yellow-500" /> Self-Healing Log
                </h3>
              </div>
              
              <div className="flex-1 p-6 overflow-y-auto custom-scrollbar space-y-4 bg-black/40">
                <p className="text-[9px] font-mono text-gray-500 uppercase tracking-widest mb-4">
                  Ajustes autónomos da IA (Últimas 48h):
                </p>
                
                {showrunnerData.selfHealingLog.map((log, i) => (
                  <div key={i} className="bg-[#121927]/80 backdrop-blur-sm border border-white/5 p-4 rounded-xl shadow-inner flex flex-col gap-3">
                    <div className="flex items-center gap-2 mb-1">
                      <AlertTriangle size={12} className="text-yellow-500" />
                      <span className="text-[9px] font-bold uppercase tracking-widest text-yellow-500 bg-yellow-500/10 px-2 py-0.5 rounded">{log.action}</span>
                    </div>
                    <p className="text-[9px] font-mono text-gray-400 leading-relaxed border-l-2 border-gray-700 pl-2">
                      <span className="text-gray-500 font-bold uppercase tracking-widest block mb-1 text-[8px]">Fricção Identificada:</span> {log.reason}
                    </p>
                    <p className="text-[10px] font-montserrat text-[#10B981] leading-relaxed bg-[#10B981]/5 p-3 rounded-lg border border-[#10B981]/20 mt-1 shadow-inner">
                      <span className="font-bold uppercase tracking-widest text-[8px] block mb-1 text-white">Correção Algorítmica:</span> {log.fix}
                    </p>
                  </div>
                ))}
              </div>
            </motion.div>

          </div>
        </div>
      )}

      {/* =====================================================================
          3. MÓDULO TELEPROMPTER (MODAL FULLSCREEN CINEMATOGRÁFICO)
          ===================================================================== */}
      <AnimatePresence>
        {activeTeleprompter && (
          <motion.div 
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} 
            className="fixed inset-0 z-[100] bg-[#020202] flex flex-col font-montserrat"
          >
            {/* Grid Overlay para foco */}
            <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:40px_40px] pointer-events-none opacity-30"></div>
            
            {/* Teleprompter Header */}
            <div className="flex items-center justify-between p-6 md:p-8 border-b border-white/10 shrink-0 bg-[#050505]/80 backdrop-blur-xl relative z-20">
              <div className="flex items-center gap-4">
                <div className="flex items-center justify-center w-8 h-8 rounded-full bg-red-500/10 border border-red-500/30">
                  <div className="w-2.5 h-2.5 bg-red-500 rounded-full animate-pulse shadow-[0_0_15px_#ef4444]"></div>
                </div>
                <div className="flex flex-col">
                  <h2 className="text-xs font-bold uppercase tracking-[0.2em] text-white flex items-center gap-2">
                    Modo Studio (Focus)
                  </h2>
                  <p className="text-[10px] font-mono text-gray-500 uppercase tracking-widest mt-1">
                    <strong className="text-[#d4af37]">{activeTeleprompter.ep}</strong> • {activeTeleprompter.title}
                  </p>
                </div>
              </div>
              <button 
                onClick={() => setActiveTeleprompter(null)} 
                className="flex items-center gap-2 px-5 py-2.5 bg-white/5 hover:bg-red-500/20 text-gray-400 hover:text-red-400 text-[10px] font-bold uppercase tracking-widest rounded-lg border border-white/10 hover:border-red-500/30 transition-all shadow-inner"
              >
                <X size={14} /> Encerrar Sessão
              </button>
            </div>

            {/* Teleprompter Display (Corpo Central) */}
            <div className="flex-1 flex flex-col items-center justify-center p-6 md:p-12 overflow-y-auto custom-scrollbar relative z-10">
              {/* Réguas de enquadramento (Viewfinder) */}
              <div className="absolute top-1/4 left-10 w-4 h-4 border-t-2 border-l-2 border-[#d4af37]/40 pointer-events-none hidden md:block"></div>
              <div className="absolute top-1/4 right-10 w-4 h-4 border-t-2 border-r-2 border-[#d4af37]/40 pointer-events-none hidden md:block"></div>
              <div className="absolute bottom-1/4 left-10 w-4 h-4 border-b-2 border-l-2 border-[#d4af37]/40 pointer-events-none hidden md:block"></div>
              <div className="absolute bottom-1/4 right-10 w-4 h-4 border-b-2 border-r-2 border-[#d4af37]/40 pointer-events-none hidden md:block"></div>
              
              <motion.div 
                initial={{ y: 50, opacity: 0, scale: 0.95 }} animate={{ y: 0, opacity: 1, scale: 1 }} transition={{ delay: 0.2 }}
                className="max-w-4xl w-full text-center space-y-16 py-10"
              >
                {/* Hook Principal */}
                <div className="relative">
                  <span className="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] font-bold uppercase tracking-widest text-[#d4af37] bg-[#d4af37]/10 px-3 py-1 rounded-full border border-[#d4af37]/20">01. O Hook Absoluto</span>
                  <p className="font-abhaya text-5xl md:text-7xl text-white leading-[1.1] font-bold drop-shadow-[0_0_30px_rgba(255,255,255,0.15)] px-4">
                    "{activeTeleprompter.hook}"
                  </p>
                </div>
                
                {/* Script Body (Ação do Especialista) */}
                <div className="relative border-l-4 border-white/10 pl-6 md:pl-10 text-left max-w-3xl mx-auto">
                  <span className="text-[10px] font-bold uppercase tracking-widest text-blue-400 block mb-4">02. Desenvolvimento (Body)</span>
                  <p className="font-montserrat text-2xl md:text-3xl text-gray-300 leading-relaxed font-light">
                    {activeTeleprompter.body_prompt || "[Desenvolvimento da Tese. O Especialista deve conectar a dor principal ao mecanismo único. Mantenha energia alta e ritmo cadenciado.]"}
                  </p>
                </div>
                
                {/* Open Loop / CTA */}
                <div className="bg-[#d4af37]/5 border border-[#d4af37]/20 p-10 rounded-3xl shadow-[0_0_50px_rgba(212,175,55,0.05)] relative overflow-hidden text-center mx-4 md:mx-auto">
                  <div className="absolute right-0 bottom-0 w-64 h-64 bg-[#d4af37]/10 rounded-full blur-[80px] pointer-events-none"></div>
                  <span className="text-[10px] text-[#d4af37] uppercase tracking-[0.3em] font-bold block mb-6 relative z-10">03. Gatilho Zeigarnik (Leia com Mistério)</span>
                  <p className="font-abhaya text-4xl md:text-5xl text-[#d4af37] leading-tight font-bold relative z-10">
                    "{activeTeleprompter.openLoop}"
                  </p>
                </div>
              </motion.div>
            </div>
            
            {/* Teleprompter Footer Controls */}
            <div className="p-6 border-t border-white/10 shrink-0 bg-[#050505]/90 backdrop-blur-md flex justify-center items-center gap-8 relative z-20">
               <button className="flex items-center gap-2 px-6 py-3 bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white text-[10px] font-bold uppercase tracking-widest rounded-lg border border-white/10 transition-colors"><RefreshCw size={14}/> Restart</button>
               <button className="w-20 h-20 rounded-full bg-white border-[4px] border-[#020202] outline outline-[2px] outline-white/20 flex items-center justify-center text-black hover:scale-105 transition-transform shadow-[0_0_30px_rgba(255,255,255,0.3)] group"><Play size={32} className="ml-1 group-hover:text-red-600 transition-colors" /></button>
               <button className="flex items-center gap-2 px-6 py-3 bg-[#d4af37]/10 hover:bg-[#d4af37] text-[#d4af37] hover:text-black text-[10px] font-bold uppercase tracking-widest rounded-lg border border-[#d4af37]/30 transition-all shadow-[0_0_15px_rgba(212,175,55,0.15)]"><Settings size={14}/> Speed 1.2x</button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

    </motion.div>
  );
}