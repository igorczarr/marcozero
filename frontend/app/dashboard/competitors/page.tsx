"use client";

import { useState, useEffect, useRef } from "react";
import { motion, Variants, AnimatePresence } from "framer-motion";
import { 
  Crosshair, Skull, Layers, Zap, Activity, ShieldAlert, 
  Terminal, ArrowRight, Database, Target, RefreshCw, ChevronDown, 
  Lock, Eye, AlertOctagon
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";

// =========================================================================
// TIPAGEM DE DADOS ESTRATÉGICOS (Mapeamento Estrito do Backend)
// =========================================================================
interface AdIntel {
  formato: string;
  copy: string;
  dias_rodando: number;
  status: string;
}

interface PostIntel {
  url: string;
  legenda: string;
  tipo: string;
}

interface CompetitorData {
  concorrente: string;
  anuncios_ativos: AdIntel[];
  posts_organicos_recentes: PostIntel[];
}

export default function CompetitorsArenaPage() {
  // O Córtex de Contexto (Global Lead Selector)
  const { tenantInfo } = useTenant();
  
  // =========================================================================
  // MÁQUINA DE ESTADOS (State Machine)
  // =========================================================================
  const [isLoading, setIsLoading] = useState(false); // Inicia false para avaliar o tenant primeiro
  const [error, setError] = useState<string | null>(null);
  
  // Dados Isolados da Arena
  const [arenaData, setArenaData] = useState<CompetitorData[]>([]);
  const [selectedTarget, setSelectedTarget] = useState<string>("");
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Estados do Motor IA (Kill Shot Protocol)
  const [isGeneratingIntel, setIsGeneratingIntel] = useState(false);
  const [warMap, setWarMap] = useState<string | null>(null);

  // =========================================================================
  // GESTÃO DE CLIQUES FORA DO DROPDOWN (UX/UI Best Practices)
  // =========================================================================
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsDropdownOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // =========================================================================
  // MOTOR DE INFILTRAÇÃO (Reativo à mudança de Lead/Tenant)
  // =========================================================================
  const fetchArenaData = async () => {
    if (!tenantInfo) return; // Barreira de segurança
    
    setIsLoading(true);
    setError(null);
    setWarMap(null); // Limpa resíduos do cliente anterior
    setArenaData([]);

    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");

      if (!token) throw new Error("Assinatura JWT ausente. Acesso negado.");

      const response = await fetch(`${API_URL}/api/scout/arena/${tenantInfo.id}`, {
        headers: { "Authorization": `Bearer ${token}` }
      });

      if (!response.ok) throw new Error("O Firewall impediu a infiltração. Verifique as credenciais.");

      const payload = await response.json();
      
      if (payload.data && payload.data.length > 0) {
        setArenaData(payload.data);
        setSelectedTarget(payload.data[0].concorrente); // Trava a mira no primeiro alvo
      }
    } catch (err: any) {
      setError(err.message || "Anomalia nos servidores do Córtex.");
    } finally {
      setIsLoading(false);
    }
  };

  // 🚀 O Gatilho Reativo: Dispara sempre que o utilizador muda de cliente
  useEffect(() => {
    if (tenantInfo) {
      fetchArenaData();
    }
  }, [tenantInfo]);

  // =========================================================================
  // O GATILHO DA IA: PROTOCOLO KILL SHOT (Analisa O Gap)
  // =========================================================================
  const handleKillShot = async () => {
    if (!tenantInfo || !tenantInfo.social_handle) return;
    
    setIsGeneratingIntel(true);
    setWarMap(null);
    
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");

      // Rota IA que analisa O NOSSO cliente vs TODOS os concorrentes
      const response = await fetch(`${API_URL}/api/scout/competitive-intel/${tenantInfo.social_handle}`, {
        headers: { "Authorization": `Bearer ${token}` }
      });

      if (!response.ok) throw new Error("A IA falhou ao compilar o mapa de guerra.");

      const result = await response.json();
      setWarMap(result.mapa_de_guerra);
    } catch (err: any) {
      alert(`[FALHA DE INTELIGÊNCIA] ${err.message}`);
    } finally {
      setIsGeneratingIntel(false);
    }
  };

  // =========================================================================
  // COREOGRAFIA (Framer Motion)
  // =========================================================================
  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.08 } }
  };
  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 20, filter: "blur(4px)" },
    visible: { opacity: 1, y: 0, filter: "blur(0px)", transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  // =========================================================================
  // BARREIRA 1: NENHUM LEAD SELECIONADO (Global Toggle State)
  // =========================================================================
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-blue-500/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">SISTEMA EM ESPERA</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          Selecione um Lead na barra de comando global superior para engajar os satélites e aceder à Arena deste cliente.
        </p>
      </div>
    );
  }

  // =========================================================================
  // BARREIRA 2: LOADING & SKELETONS
  // =========================================================================
  if (isLoading) {
    return (
      <div className="flex flex-col gap-6 w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="flex flex-col gap-3">
            <div className="w-32 h-4 bg-white/5 rounded animate-pulse"></div>
            <div className="w-64 h-10 bg-white/5 rounded-lg animate-pulse"></div>
          </div>
          <div className="w-48 h-10 bg-white/5 rounded-lg animate-pulse"></div>
        </div>
        <div className="h-64 bg-red-900/5 rounded-2xl border border-red-500/10 animate-shimmer relative overflow-hidden"></div>
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <div className="h-[400px] bg-white/5 rounded-2xl animate-shimmer"></div>
          <div className="h-[400px] bg-white/5 rounded-2xl animate-shimmer"></div>
        </div>
      </div>
    );
  }

  // =========================================================================
  // BARREIRA 3: ERROS DE LIGAÇÃO
  // =========================================================================
  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center glass-panel rounded-2xl border-dashed border-red-500/30 m-4 p-10">
        <ShieldAlert size={48} className="text-red-500 mb-6 drop-shadow-[0_0_15px_rgba(239,68,68,0.5)]" />
        <h2 className="font-abhaya text-3xl text-white mb-2 tracking-widest">FIREWALL DETETOU ANOMALIA</h2>
        <p className="font-mono text-[10px] uppercase tracking-widest text-gray-400 mb-8 max-w-md leading-relaxed">{error}</p>
        <button onClick={fetchArenaData} className="px-6 py-3 bg-red-500/10 text-red-400 border border-red-500/30 text-[10px] font-bold uppercase tracking-widest rounded-lg hover:bg-red-500 hover:text-white transition-all shadow-[0_0_20px_rgba(239,68,68,0.15)] flex items-center gap-2">
          <RefreshCw size={14} /> Forçar Nova Infiltração
        </button>
      </div>
    );
  }

  // =========================================================================
  // BARREIRA 4: ARENA VAZIA (Lead sem concorrentes cadastrados)
  // =========================================================================
  if (arenaData.length === 0) {
    return (
      <div className="glass-panel rounded-3xl flex flex-col items-center justify-center py-32 text-center border-dashed border-white/10 m-4 relative overflow-hidden">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-[#d4af37]/5 blur-[100px] rounded-full pointer-events-none"></div>
        <Target size={56} className="text-[#d4af37]/30 mb-6 relative z-10" />
        <h3 className="font-abhaya text-3xl text-white mb-3 relative z-10 tracking-wide">Arena Desativada</h3>
        <p className="text-[11px] text-gray-400 font-mono mb-6 max-w-md leading-relaxed relative z-10 uppercase tracking-widest">
          O cliente estratégico <strong className="text-white">[{tenantInfo.name}]</strong> não possui concorrentes mapeados.
        </p>
        <p className="text-sm text-gray-500 font-sans max-w-lg relative z-10">
          Adicione alvos nas configurações do sistema (System Config) para ativar o radar de espionagem, mapeamento de Ads e o protocolo Kill Shot da IA.
        </p>
      </div>
    );
  }

  // Dados do Alvo Atualmente Selecionado
  const currentTargetData = arenaData.find(c => c.concorrente === selectedTarget) || arenaData[0];

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6">
      
      {/* =====================================================================
          1. HEADER TÁTICO & TARGET SELECTOR (Glassmorphism Dropdown)
          ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-red-500 rounded-full animate-pulse shadow-[0_0_8px_#EF4444]"></div>
            <span className="font-mono text-[9px] text-red-400 uppercase tracking-widest font-bold">
              Pilar 03 • Auditor Corporativo (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            A <span className="text-red-500 drop-shadow-[0_0_15px_rgba(239,68,68,0.3)]">Arena</span>
          </h1>
        </div>

        {/* O Selector de Alvos Dropdown Sênior */}
        <div className="flex items-center gap-4 relative" ref={dropdownRef}>
          <div className="flex flex-col items-end mr-2">
            <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold mb-1.5">Alvo de Espionagem</span>
            
            <div className="relative">
              <button 
                onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                className="flex items-center gap-4 glass-panel bg-[#050505]/90 border border-white/10 px-5 py-2.5 rounded-xl hover:border-red-500/50 transition-all shadow-inner min-w-[220px] justify-between group"
              >
                <div className="flex items-center gap-2">
                  <Eye size={12} className="text-red-500" />
                  <span className="text-[11px] font-mono text-white font-bold truncate group-hover:text-red-400 transition-colors">
                    @{selectedTarget}
                  </span>
                </div>
                <ChevronDown size={14} className={`text-gray-500 transition-transform ${isDropdownOpen ? 'rotate-180' : ''}`} />
              </button>

              <AnimatePresence>
                {isDropdownOpen && (
                  <motion.div 
                    initial={{ opacity: 0, y: 10, scale: 0.95 }} 
                    animate={{ opacity: 1, y: 0, scale: 1 }} 
                    exit={{ opacity: 0, y: 10, scale: 0.95 }}
                    transition={{ duration: 0.2 }}
                    className="absolute top-full right-0 mt-2 w-full glass-panel bg-[#050505]/95 border border-white/10 rounded-xl shadow-[0_20px_50px_rgba(0,0,0,0.8)] overflow-hidden z-50 flex flex-col"
                  >
                    <div className="p-2 border-b border-white/5 bg-black/40">
                      <span className="text-[8px] uppercase tracking-widest font-mono text-gray-500 px-2">Alvos Disponíveis</span>
                    </div>
                    <div className="max-h-60 overflow-y-auto custom-scrollbar">
                      {arenaData.map((comp) => (
                        <button 
                          key={comp.concorrente}
                          onClick={() => { 
                            setSelectedTarget(comp.concorrente); 
                            setIsDropdownOpen(false); 
                            setWarMap(null); // Obriga o utilizador a gerar nova IA para o novo alvo
                          }}
                          className={`w-full px-4 py-3 text-left text-[11px] font-mono transition-colors border-b border-white/5 last:border-0 flex items-center justify-between ${selectedTarget === comp.concorrente ? 'bg-red-500/10 text-red-400 font-bold' : 'text-gray-400 hover:bg-white/5 hover:text-white'}`}
                        >
                          @{comp.concorrente}
                          {selectedTarget === comp.concorrente && <Crosshair size={12} className="text-red-500" />}
                        </button>
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </header>

      {/* =====================================================================
          2. PROTOCOLO KILL SHOT (O VEREDITO DA IA)
          ===================================================================== */}
      <motion.section variants={itemVariants} className="bg-red-950/10 backdrop-blur-xl border border-red-500/30 p-6 md:p-8 rounded-3xl shadow-[inset_0_0_60px_rgba(239,68,68,0.05),_0_20px_60px_rgba(0,0,0,0.4)] flex flex-col relative overflow-hidden group hover:border-red-500/40 transition-colors">
        {/* Glow Vermelho Lateral Lateral */}
        <div className="absolute top-0 right-0 w-1.5 h-full bg-red-500 shadow-[0_0_20px_#EF4444] opacity-80 group-hover:opacity-100 transition-opacity"></div>
        
        <div className="flex flex-col xl:flex-row gap-8 justify-between relative z-10">
          
          {/* Coluna Esquerda: Comando */}
          <div className="flex flex-col w-full xl:w-[35%] justify-between">
            <div>
              <h2 className="text-[10px] text-red-500 uppercase tracking-[0.2em] font-bold flex items-center gap-2 mb-6">
                <Skull size={14} /> Protocolo Kill Shot
              </h2>
              
              <div className="flex flex-col gap-2 mb-6">
                <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Alvo Trancado:</span>
                <span className="text-3xl lg:text-4xl font-mono font-bold text-white drop-shadow-[0_0_10px_rgba(239,68,68,0.3)] tracking-tighter truncate">
                  @{selectedTarget}
                </span>
              </div>

              <p className="text-[11px] text-gray-400 font-montserrat leading-relaxed border-l-2 border-red-500/30 pl-3">
                O motor de inteligência analisará a oferta global, padrões de tráfego orgânico e os criativos em circulação da concorrência para identificar <strong className="text-white font-normal">Gaps Estruturais</strong> e formular o nosso contra-ataque.
              </p>
            </div>
            
            <button 
              onClick={handleKillShot}
              disabled={isGeneratingIntel}
              className="mt-8 bg-[#0a0a0a] text-red-500 border border-red-500/30 hover:bg-red-500 hover:text-white hover:shadow-[0_0_30px_rgba(239,68,68,0.3)] px-6 py-4 rounded-xl text-[10px] font-bold uppercase tracking-[0.2em] transition-all flex items-center justify-center gap-3 w-full disabled:opacity-50 overflow-hidden relative group/btn"
            >
              {!isGeneratingIntel && <div className="absolute inset-0 bg-gradient-to-r from-transparent via-red-500/10 to-transparent -translate-x-full group-hover/btn:animate-[shimmer_1.5s_infinite]"></div>}
              {isGeneratingIntel ? (
                <><Activity size={16} className="animate-spin" /> Processando Telemetria...</>
              ) : (
                <><Crosshair size={16} /> Executar Auditoria IA</>
              )}
            </button>
          </div>

          {/* Coluna Direita: Terminal do Mapa de Guerra */}
          <div className="flex-1 flex flex-col gap-3 min-w-[50%]">
            <div className="flex justify-between items-center border-b border-red-500/10 pb-2">
              <span className="text-[9px] text-gray-500 uppercase tracking-widest font-bold">Córtex (Output Terminal)</span>
              {warMap && <span className="text-[8px] font-mono text-[#10B981] bg-[#10B981]/10 px-2 py-0.5 rounded border border-[#10B981]/20"><Activity size={8} className="inline mr-1"/>Decodificado</span>}
            </div>
            
            <div className="bg-[#050505] p-6 rounded-2xl border border-red-500/20 shadow-inner h-full min-h-[250px] flex flex-col relative overflow-hidden">
              {/* Scanline Effect */}
              <div className="absolute inset-0 bg-[linear-gradient(transparent_50%,rgba(0,0,0,0.25)_50%)] bg-[length:100%_4px] pointer-events-none opacity-20"></div>

              {warMap ? (
                <div className="text-[11px] md:text-xs font-mono text-gray-300 leading-relaxed overflow-y-auto custom-scrollbar h-[250px] whitespace-pre-wrap relative z-10 selection:bg-red-500/30 selection:text-white">
                  {/* Se o markdown usar ** para negrito, podemos fazer um replace simples aqui se necessário, mas o whitespace-pre-wrap já cuida das quebras de linha com elegância */}
                  {warMap}
                </div>
              ) : isGeneratingIntel ? (
                <div className="w-full h-full flex flex-col items-center justify-center gap-4 text-red-500/60 relative z-10">
                  <Terminal size={32} className="animate-pulse" />
                  <span className="text-[10px] font-mono uppercase tracking-[0.3em] animate-pulse">Dissecando Infraestrutura...</span>
                  {/* Progress Bar Fictícia Cinematográfica */}
                  <div className="w-48 h-1 bg-red-950 rounded-full overflow-hidden mt-2">
                    <motion.div initial={{ width: "0%" }} animate={{ width: "100%" }} transition={{ duration: 15, ease: "linear" }} className="h-full bg-red-500 shadow-[0_0_10px_#EF4444]" />
                  </div>
                </div>
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center text-center relative z-10 opacity-40">
                  <AlertOctagon size={32} className="text-gray-600 mb-3" />
                  <span className="text-[10px] font-mono text-gray-500 uppercase tracking-widest max-w-xs leading-relaxed">
                    Terminal em Standby. <br/>Aguardando permissão para abrir fogo.
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>
      </motion.section>

      {/* =====================================================================
          3. ARSENAL (ADS) E ORGÂNICO (DADOS VIVOS DA API)
          ===================================================================== */}
      <section className="grid grid-cols-1 xl:grid-cols-2 gap-6 items-stretch">
        
        {/* ADS PROFIT POOLS (Anúncios Ativos) */}
        <motion.div variants={itemVariants} className="glass-panel border border-white/5 rounded-3xl shadow-[0_15px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden group">
          {/* Fundo Glow Decorativo */}
          <div className="absolute top-[-50px] right-[-50px] w-64 h-64 bg-[#d4af37]/5 rounded-full blur-[60px] pointer-events-none group-hover:bg-[#d4af37]/10 transition-colors duration-700"></div>
          
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a]/50 flex justify-between items-center relative z-10">
            <div className="flex flex-col gap-1">
              <h2 className="text-[11px] text-[#d4af37] uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                <Database size={16} /> Ads Profit Pools
              </h2>
              <span className="text-[9px] text-gray-500 font-mono pl-6">Biblioteca de Anúncios Ativos</span>
            </div>
            <span className="text-[8px] font-mono text-[#d4af37] bg-[#d4af37]/10 px-2.5 py-1 rounded border border-[#d4af37]/20 shadow-inner">Scrape Real-Time</span>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar flex flex-col gap-4 max-h-[400px] relative z-10">
            {currentTargetData.anuncios_ativos.length > 0 ? (
              currentTargetData.anuncios_ativos.map((ad, i) => (
                <div key={i} className="flex flex-col bg-[#121927]/60 backdrop-blur-md p-5 rounded-2xl border border-white/5 hover:border-[#d4af37]/40 transition-colors shadow-lg">
                  <div className="flex justify-between items-start mb-4">
                    <span className="text-[10px] font-bold text-white uppercase tracking-widest bg-white/5 px-2 py-1 rounded">
                      Gancho Base
                    </span>
                    <span className="text-[9px] font-mono text-[#10B981] flex items-center gap-1.5">
                      <div className="w-1.5 h-1.5 bg-[#10B981] rounded-full animate-pulse"></div>
                      {ad.dias_rodando} Dias Ativo
                    </span>
                  </div>
                  <p className="text-xs text-gray-300 font-montserrat italic border-l-2 border-[#d4af37]/40 pl-3.5 mb-4 leading-relaxed tracking-wide">
                    "{ad.copy}"
                  </p>
                  <div className="flex justify-between items-center text-[9px] text-gray-500 uppercase font-bold pt-3 border-t border-white/5">
                    <span className="flex items-center gap-1.5"><Layers size={10} className="text-[#d4af37]"/> Formato: <strong className="text-white ml-1">{ad.formato}</strong></span>
                    <span className="flex items-center gap-1.5 text-gray-400 bg-black px-2 py-1 rounded border border-white/5 shadow-inner">
                      <Activity size={10}/> {ad.status}
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <div className="w-full h-full flex flex-col items-center justify-center text-center p-8 opacity-50">
                <Database size={32} className="text-gray-600 mb-3" />
                <span className="text-[10px] font-mono text-gray-400 uppercase tracking-widest max-w-xs leading-relaxed">Nenhum anúncio detetado em circulação para este alvo.</span>
              </div>
            )}
          </div>
        </motion.div>

        {/* TRAÇÃO ORGÂNICA (Últimos Posts) */}
        <motion.div variants={itemVariants} className="glass-panel border border-white/5 rounded-3xl shadow-[0_15px_50px_rgba(0,0,0,0.5)] flex flex-col relative overflow-hidden group">
          {/* Fundo Glow Decorativo */}
          <div className="absolute top-[-50px] right-[-50px] w-64 h-64 bg-blue-500/5 rounded-full blur-[60px] pointer-events-none group-hover:bg-blue-500/10 transition-colors duration-700"></div>
          
          <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a]/50 flex justify-between items-center relative z-10">
            <div className="flex flex-col gap-1">
              <h2 className="text-[11px] text-blue-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                <Layers size={16} /> Tração Orgânica
              </h2>
              <span className="text-[9px] text-gray-500 font-mono pl-6">Conteúdo visual recente</span>
            </div>
          </div>
          
          <div className="flex-1 p-6 md:p-8 overflow-y-auto custom-scrollbar flex flex-col gap-4 max-h-[400px] relative z-10">
            {currentTargetData.posts_organicos_recentes.length > 0 ? (
              currentTargetData.posts_organicos_recentes.map((post, i) => (
                <div key={i} className="flex flex-col bg-[#121927]/60 backdrop-blur-md p-5 rounded-2xl border border-white/5 hover:border-blue-500/40 transition-colors shadow-lg">
                  <div className="flex justify-between items-start mb-3">
                    <span className="text-[10px] font-bold text-white uppercase tracking-widest bg-white/5 px-2 py-1 rounded text-blue-400">
                      Contexto
                    </span>
                    <span className="text-[9px] font-mono text-gray-400 bg-black px-2.5 py-1 rounded border border-white/10 shadow-inner">
                      {post.tipo}
                    </span>
                  </div>
                  <p className="text-xs text-gray-300 font-montserrat border-l-2 border-blue-500/40 pl-3.5 mb-2 leading-relaxed line-clamp-3">
                    {post.legenda || "Conteúdo visual sem legenda indexada."}
                  </p>
                  <a href={post.url} target="_blank" rel="noreferrer" className="mt-4 text-[9px] text-blue-400 hover:text-white uppercase tracking-widest font-bold flex items-center gap-1.5 transition-colors self-end bg-blue-500/10 px-3 py-1.5 rounded-lg border border-blue-500/20">
                    Acionar Fonte Original <ArrowRight size={12} />
                  </a>
                </div>
              ))
            ) : (
              <div className="w-full h-full flex flex-col items-center justify-center text-center p-8 opacity-50">
                <Layers size={32} className="text-gray-600 mb-3" />
                <span className="text-[10px] font-mono text-gray-400 uppercase tracking-widest max-w-xs leading-relaxed">O radar não capturou nenhuma publicação orgânica nas últimas horas.</span>
              </div>
            )}
          </div>
        </motion.div>

      </section>

    </motion.div>
  );
}