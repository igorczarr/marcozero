"use client";

import { useEffect, useState } from "react";
import { ClientOnboarding } from "@/components/onboarding/ClientOnboarding";
import { LinkpageSetup } from "@/components/onboarding/LinkpageSetup";
import { Lock, FileText, CheckCircle2, Clock, ArrowRight, LayoutDashboard } from "lucide-react";
import { CentralDashboard } from "@/components/central/CentralDashboard";
import { MarcoZeroBipolarView } from "@/components/dashboard/MarcoZeroBipolarView";

export default function DashboardHome() {
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState<any>(null);
  const [showSetup, setShowSetup] = useState(false);
  const [previewBipolar, setPreviewBipolar] = useState(true);

  const fetchStatus = async () => {
    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      
      const res = await fetch(`${API_URL}/api/client-portal/status`, {
        headers: {
          "Authorization": `Bearer ${token}`
        }
      });
      
      if (res.ok) {
        const data = await res.json();
        setStatus(data);
      }
    } catch (err) {
      console.error("Erro ao checar status:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="w-12 h-12 border-4 border-[#1E293B] border-t-[#C5A059] rounded-full animate-spin"></div>
      </div>
    );
  }

  // Marco Zero: Sistema de Crescimento Digital (a própria view orienta a configuração da página)
  if (previewBipolar) {
    return <MarcoZeroBipolarView />;
  }

  // 1. Prioridade: Boas-vindas e Configuração Inicial
  if (!status?.linkpage_completed) {
    if (!showSetup) {
      return (
        <div className="max-w-4xl mx-auto py-6">
          <header className="mb-8 text-center sm:text-left">
            <div className="inline-flex items-center gap-2 px-3 py-1 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-xs font-semibold uppercase tracking-widest text-[#C5A059] mb-4">
              <span>Conta Ativada</span>
              <span>·</span>
              <span>{status?.project_name || "Seu Negócio"}</span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-playfair font-bold text-[#F5F5F0] mb-3">
              Olá, {status?.client_name || "Estrategista"}.
            </h1>
            <p className="text-[#9CA3AF] text-base max-w-2xl leading-relaxed">
              Seja bem-vindo ao Marco Zero. Combinamos estudo real da sua persona, radar vivo de mercado e nosso Swipe File para transformar atenção nas redes sociais em fãs e clientes.
            </p>
          </header>

          {/* Roteiro Real de Entrega (Sem porcentagens inventadas) */}
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 sm:p-8 mb-8 shadow-xl">
            <h2 className="text-xs uppercase tracking-widest text-[#9CA3AF] font-bold mb-6">
              Roteiro de Implementação da sua Operação
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 relative">
              {/* Etapa 1 */}
              <div className="bg-[#111827] border border-[#C5A059]/40 rounded-xl p-5 relative overflow-hidden">
                <div className="absolute top-0 left-0 right-0 h-1 bg-[#C5A059]" />
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-[#C5A059] uppercase tracking-wider">Etapa 1</span>
                  <span className="inline-block w-2 h-2 rounded-full bg-[#C5A059] animate-pulse" />
                </div>
                <h3 className="text-sm font-bold text-[#F8FAFC] mb-1">Perfil Autoral</h3>
                <p className="text-xs text-[#9CA3AF] leading-relaxed mb-3">
                  Alinhamento da sua oferta, promessa principal e links essenciais de contato.
                </p>
                <span className="inline-block text-[11px] font-medium text-[#C5A059] bg-[#C5A059]/10 px-2 py-0.5 rounded">
                  Ação Imediata (~5 min)
                </span>
              </div>

              {/* Etapa 2 */}
              <div className="bg-[#111827]/60 border border-[#1E293B] rounded-xl p-5 opacity-80">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-[#64748B] uppercase tracking-wider">Etapa 2</span>
                  <Lock className="w-3.5 h-3.5 text-[#64748B]" />
                </div>
                <h3 className="text-sm font-bold text-[#CBD5E1] mb-1">Mapa Estratégico</h3>
                <p className="text-xs text-[#64748B] leading-relaxed mb-3">
                  5 volumes aprofundados: Persona, Branding, Mercado, Copy e Linha Editorial.
                </p>
                <span className="inline-block text-[11px] font-medium text-[#64748B] bg-[#1E293B] px-2 py-0.5 rounded">
                  Após Alinhamento
                </span>
              </div>

              {/* Etapa 3 */}
              <div className="bg-[#111827]/60 border border-[#1E293B] rounded-xl p-5 opacity-80">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-[#64748B] uppercase tracking-wider">Etapa 3</span>
                  <Lock className="w-3.5 h-3.5 text-[#64748B]" />
                </div>
                <h3 className="text-sm font-bold text-[#CBD5E1] mb-1">Página Exclusiva</h3>
                <p className="text-xs text-[#64748B] leading-relaxed mb-3">
                  Sua página no ar sob medida para o seu público, com 2 revisões inclusas.
                </p>
                <span className="inline-block text-[11px] font-medium text-[#64748B] bg-[#1E293B] px-2 py-0.5 rounded">
                  Desenvolvimento Autoral
                </span>
              </div>

              {/* Etapa 4 */}
              <div className="bg-[#111827]/60 border border-[#1E293B] rounded-xl p-5 opacity-80">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-[#64748B] uppercase tracking-wider">Etapa 4</span>
                  <Lock className="w-3.5 h-3.5 text-[#64748B]" />
                </div>
                <h3 className="text-sm font-bold text-[#CBD5E1] mb-1">Primeira Vitória</h3>
                <p className="text-xs text-[#64748B] leading-relaxed mb-3">
                  Execução da primeira melhoria comercial prática no seu canal de vendas.
                </p>
                <span className="inline-block text-[11px] font-medium text-[#64748B] bg-[#1E293B] px-2 py-0.5 rounded">
                  Aplicação Prática
                </span>
              </div>
            </div>
          </div>

          {/* Único Botão de Ação */}
          <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 sm:p-8 flex flex-col sm:flex-row items-center justify-between gap-6">
            <div>
              <h3 className="text-lg font-bold text-[#F8FAFC] mb-1">Pronto para começar?</h3>
              <p className="text-sm text-[#9CA3AF]">
                Configure os links e dados essenciais da sua presença digital autoral agora.
              </p>
            </div>
            <button
              onClick={() => setShowSetup(true)}
              className="w-full sm:w-auto px-8 py-4 bg-gradient-to-r from-[#C5A059] to-[#E5C378] hover:from-[#B8934B] hover:to-[#D4B267] text-[#050811] font-bold text-sm rounded-xl transition-all shadow-lg shadow-[#C5A059]/20 flex items-center justify-center gap-3 whitespace-nowrap"
            >
              <span>Começar configuração</span>
              <CheckCircle2 className="w-4 h-4" />
            </button>
          </div>
        </div>
      );
    }

    return (
      <div className="max-w-4xl mx-auto">
        <div className="mb-6 flex items-center justify-between">
          <button
            onClick={() => setShowSetup(false)}
            className="text-xs text-[#9CA3AF] hover:text-[#F8FAFC] transition-colors"
          >
            ← Voltar para a visão geral
          </button>
        </div>
        <LinkpageSetup onComplete={fetchStatus} />
      </div>
    );
  }

  // 2. Se a linkpage está feita, mas o onboarding V8 não, exibe o formulário de Inteligência
  if (!status?.onboarding_completed) {
    return (
      <div className="max-w-6xl mx-auto">
        <header className="mb-8">
          <h1 className="text-3xl font-playfair font-bold text-[#F5F5F0] mb-2">Olá, {status?.client_name || "Estrategista"}.</h1>
          <p className="text-[#9CA3AF]">Sua Linkpage foi configurada! Agora, inicie sua sessão de alinhamento. Nossa equipe de agentes requer as diretrizes da sua operação para iniciar a extração de dados.</p>
        </header>
        <ClientOnboarding />
      </div>
    );
  }

  // 3. Se ambos completados, exibe a visão geral
  const { days_active, unlocked_volumes, generation_status, queue_position } = status;

  if (generation_status === "QUEUED" || generation_status === "PROCESSING") {
    return (
      <div className="max-w-4xl mx-auto">
        <header className="mb-8">
          <h1 className="text-3xl font-playfair font-bold text-[#F5F5F0] mb-2">Olá, {status?.client_name || "Estrategista"}.</h1>
          <p className="text-[#9CA3AF]">A engenharia da sua marca foi iniciada e o processamento de dados está em andamento.</p>
        </header>
        
        <div className="bg-[#0B101E] border border-[#4A3B32]/30 rounded-xl p-12 flex flex-col items-center justify-center text-center">
          <div className="w-16 h-16 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin mb-6"></div>
          
          {generation_status === "QUEUED" ? (
            <>
              <h2 className="text-xl font-bold text-white mb-2">Você está na fila de processamento</h2>
              <p className="text-[#9CA3AF] mb-6 max-w-md">
                Nossa equipe de agentes realiza extrações e análises profundas no mercado, YouTube e Google.
                Para garantir o mais alto nível de sofisticação dos dados, processamos as engenharias sequencialmente.
              </p>
              <div className="flex gap-4">
                <div className="bg-[#162032] border border-[#4A3B32]/30 px-6 py-3 rounded-lg">
                  <span className="block text-xs text-neutral-500 uppercase tracking-wider mb-1">Sua Posição</span>
                  <span className="block text-2xl font-bold text-[#C5A059]">#{queue_position}</span>
                </div>
                <div className="bg-[#162032] border border-[#4A3B32]/30 px-6 py-3 rounded-lg">
                  <span className="block text-xs text-neutral-500 uppercase tracking-wider mb-1">Tempo Estimado</span>
                  <span className="block text-2xl font-bold text-[#C5A059]">~{queue_position * 12} min</span>
                </div>
              </div>
            </>
          ) : (
            <>
              <h2 className="text-xl font-bold text-[#C5A059] mb-2">Processando Agora!</h2>
              <p className="text-[#9CA3AF] mb-6 max-w-md">
                Nossa equipe de especialistas está ativamente elaborando seus materiais neste exato momento.
                Isto levará entre 8 a 15 minutos.
              </p>
            </>
          )}
        </div>
      </div>
    );
  }

  const handleDownload = async (filename: string) => {
    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      
      const res = await fetch(`${API_URL}/api/client-portal/download/${status.tenant_id}/${filename}`, {
        headers: {
          "Authorization": `Bearer ${token}`
        }
      });

      if (!res.ok) {
        alert("Documento ainda não disponível ou erro no acesso.");
        return;
      }

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error("Erro ao baixar PDF:", err);
      alert("Erro ao baixar documento.");
    }
  };

  return (
    <div className="w-full">
      <MarcoZeroBipolarView />
    </div>
  );
}
