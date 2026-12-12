"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  ChevronRight,
  ChevronLeft,
  CheckCircle2,
  Cloud,
  CloudCheck,
  AlertCircle,
  Upload,
  Image as ImageIcon,
  HelpCircle,
  ArrowRight,
  ShieldCheck,
  Info,
  Clock,
  Layers,
} from "lucide-react";

interface MissingField {
  code: string;
  label: string;
  category: string;
  is_required: boolean;
}

interface BrandAssetItem {
  id: number;
  asset_type: string;
  filename: string;
  size_bytes: number;
  url: string;
}

export function ClientOnboarding() {
  const router = useRouter();
  const [currentStep, setCurrentStep] = useState(1);
  const [loadingDraft, setLoadingDraft] = useState(true);
  const [saveStatus, setSaveStatus] = useState<"saved" | "saving" | "error">("saved");
  const [completeness, setCompleteness] = useState(0);
  const [isMinimalComplete, setIsMinimalComplete] = useState(false);
  const [missingFields, setMissingFields] = useState<MissingField[]>([]);
  const [brandAssets, setBrandAssets] = useState<BrandAssetItem[]>([]);
  const [minimalUnlocked, setMinimalUnlocked] = useState(false);
  const [uploadingAsset, setUploadingAsset] = useState(false);
  const [rightsAuthorized, setRightsAuthorized] = useState(true);

  const [answers, setAnswers] = useState<Record<string, any>>({
    // Camada Mínima (~5 min)
    project_name: "",
    niche: "",
    expert_instagram: "",
    city_state: "",
    primary_goal: "gerar_contatos_whatsapp",
    offer_description: "",
    problem_solved: "",
    ticket_price: "",
    // Camada de Aprofundamento
    tangible_result: "",
    differentiation: "",
    buyer_audience: "",
    voice_objections: "",
    competitors: "",
    competitors_skipped: false,
    has_visual_id: "",
    brand_logo_skipped: false
  });

  const saveTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getAuthHeaders = () => {
    const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
    return {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`
    };
  };

  // 1. Carregar rascunho inicial do servidor (AC-03: sem perda de dados ao recarregar)
  useEffect(() => {
    const fetchDraft = async () => {
      try {
        const res = await fetch(`${API_URL}/api/client-portal/briefing/draft`, {
          headers: getAuthHeaders()
        });
        if (res.ok) {
          const data = await res.json();
          if (data.answers && Object.keys(data.answers).length > 0) {
            setAnswers((prev) => ({ ...prev, ...data.answers }));
          }
          if (data.current_step) setCurrentStep(data.current_step);
          if (typeof data.completeness === "number") setCompleteness(data.completeness);
          if (typeof data.is_minimal_complete === "boolean") {
            setIsMinimalComplete(data.is_minimal_complete);
          }
          if (data.missing_fields) setMissingFields(data.missing_fields);
          if (data.brand_assets) setBrandAssets(data.brand_assets);
        }
      } catch (err) {
        console.error("Erro ao carregar rascunho de briefing:", err);
      } finally {
        setLoadingDraft(false);
      }
    };
    fetchDraft();
  }, [API_URL]);

  // 2. Autosave com debounce (700ms)
  const triggerAutosave = useCallback(
    (newAnswers: Record<string, any>, step: number) => {
      setSaveStatus("saving");
      if (saveTimeoutRef.current) clearTimeout(saveTimeoutRef.current);

      saveTimeoutRef.current = setTimeout(async () => {
        try {
          const res = await fetch(`${API_URL}/api/client-portal/briefing/draft`, {
            method: "PATCH",
            headers: getAuthHeaders(),
            body: JSON.stringify({ answers: newAnswers, current_step: step })
          });

          if (res.ok) {
            const data = await res.json();
            setCompleteness(data.completeness || 0);
            setIsMinimalComplete(data.is_minimal_complete || false);
            setMissingFields(data.missing_fields || []);
            setSaveStatus("saved");
          } else {
            setSaveStatus("error");
          }
        } catch (err) {
          setSaveStatus("error");
        }
      }, 700);
    },
    [API_URL]
  );

  const handleFieldChange = (field: string, value: any) => {
    const updated = { ...answers, [field]: value };
    setAnswers(updated);
    triggerAutosave(updated, currentStep);
  };

  const handleStepChange = (newStep: number) => {
    setCurrentStep(newStep);
    triggerAutosave(answers, newStep);
  };

  // 3. Conclusão da Camada Mínima
  const handleCompleteMinimal = async () => {
    try {
      const res = await fetch(`${API_URL}/api/client-portal/briefing/submit-minimal`, {
        method: "POST",
        headers: getAuthHeaders()
      });
      if (res.ok) {
        setMinimalUnlocked(true);
      }
    } catch (err) {
      console.error("Erro ao enviar camada essencial:", err);
    }
  };

  // 4. Upload de Ativo de Marca (Logo / Foto)
  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>, assetType: string) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploadingAsset(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("asset_type", assetType);
    formData.append("rights_authorized", String(rightsAuthorized));

    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const res = await fetch(`${API_URL}/api/client-portal/briefing/upload-asset`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`
        },
        body: formData
      });

      if (res.ok) {
        const data = await res.json();
        setBrandAssets((prev) => [
          {
            id: data.asset_id,
            asset_type: data.asset_type,
            filename: data.filename,
            size_bytes: data.size_bytes,
            url: data.url
          },
          ...prev
        ]);
        handleFieldChange("brand_logo_uploaded", data.url);
      } else {
        alert("Erro ao enviar imagem. Verifique o tamanho (máx 10MB) e formato (PNG, JPEG, SVG).");
      }
    } catch (err) {
      alert("Falha na rede ao enviar arquivo.");
    } finally {
      setUploadingAsset(false);
    }
  };

  const totalSteps = 6;

  if (loadingDraft) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[40vh] text-center">
        <div className="w-10 h-10 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin mb-4" />
        <p className="text-sm text-[#9CA3AF]">Sincronizando seu rascunho seguro...</p>
      </div>
    );
  }

  // Card comemorativo ao completar a Camada Mínima
  if (minimalUnlocked) {
    return (
      <div className="bg-[#0B101E] border border-[#C5A059]/40 rounded-2xl p-8 sm:p-10 max-w-2xl mx-auto shadow-2xl text-center">
        <div className="w-16 h-16 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full flex items-center justify-center mx-auto mb-6 text-[#C5A059]">
          <ShieldCheck className="w-8 h-8" />
        </div>
        <span className="text-xs font-bold uppercase tracking-widest text-[#C5A059] bg-[#C5A059]/10 px-3 py-1 rounded-full inline-block mb-3">
          Camada Essencial Concluída
        </span>
        <h2 className="text-2xl sm:text-3xl font-playfair font-bold text-[#F8FAFC] mb-3">
          Sua presença essencial está configurada!
        </h2>
        <p className="text-sm text-[#9CA3AF] max-w-lg mx-auto leading-relaxed mb-8">
          Nossa equipe já possui os dados fundamentais para estruturar sua operação. Seu plano de ação comercial imediato foi liberado na sua Central.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button
            onClick={() => {
              window.location.reload();
            }}
            className="px-6 py-3.5 bg-gradient-to-r from-[#C5A059] to-[#E5C378] text-[#050811] font-bold text-sm rounded-xl shadow-lg shadow-[#C5A059]/20 hover:opacity-95 transition-all flex items-center justify-center gap-2"
          >
            <span>Ir para Minha Central Orion</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            onClick={() => {
              setMinimalUnlocked(false);
              setCurrentStep(4);
            }}
            className="px-6 py-3.5 bg-[#162032] hover:bg-[#1E293B] border border-[#334155] text-sm font-semibold text-[#F8FAFC] rounded-xl transition-colors"
          >
            Aprofundar meu estudo agora (+5 min)
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto w-full">
      {/* CABEÇALHO DO ONBOARDING PROGRESSIVO */}
      <div className="mb-6 flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-[#1E293B] pb-6">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="text-xs font-bold uppercase tracking-widest text-[#C5A059]">
              {currentStep <= 3 ? "Camada 1: Essencial (~5 min)" : "Camada 2: Aprofundamento Contextual"}
            </span>
            <span className="text-xs text-[#64748B]">·</span>
            <span className="text-xs text-[#9CA3AF]">Bloco {currentStep} de {totalSteps}</span>
          </div>
          <h1 className="text-2xl font-playfair font-bold text-[#F5F5F0]">
            Alinhamento Estratégico do Negócio
          </h1>
        </div>

        {/* INDICADOR DE AUTOSAVE EM TEMPO REAL (AC-03, AC-12) */}
        <div className="flex items-center gap-4">
          <div className="text-right">
            <span className="block text-xs text-[#64748B]">Completude Real</span>
            <span className="text-sm font-bold text-[#C5A059]">{completeness}%</span>
          </div>
          <div className="h-8 w-px bg-[#1E293B]" />
          <div>
            {saveStatus === "saving" && (
              <span className="inline-flex items-center gap-1.5 text-xs text-[#9CA3AF]">
                <Cloud className="w-3.5 h-3.5 animate-pulse text-[#C5A059]" />
                Salvando rascunho...
              </span>
            )}
            {saveStatus === "saved" && (
              <span className="inline-flex items-center gap-1.5 text-xs text-emerald-400">
                <CheckCircle2 className="w-3.5 h-3.5" />
                Salvo na nuvem
              </span>
            )}
            {saveStatus === "error" && (
              <button
                onClick={() => triggerAutosave(answers, currentStep)}
                className="inline-flex items-center gap-1.5 text-xs text-amber-400 hover:underline"
              >
                <AlertCircle className="w-3.5 h-3.5" />
                Preservado no navegador (Tentar sincronizar)
              </button>
            )}
          </div>
        </div>
      </div>

      {/* BARRA DE PROGRESSO COM MARCO DE TRANSIÇÃO */}
      <div className="mb-8">
        <div className="h-1.5 w-full bg-[#162032] rounded-full overflow-hidden relative">
          <motion.div
            className="h-full bg-gradient-to-r from-[#C5A059] to-[#E5C378]"
            initial={{ width: 0 }}
            animate={{ width: `${(currentStep / totalSteps) * 100}%` }}
            transition={{ duration: 0.3 }}
          />
        </div>
        <div className="flex justify-between text-[11px] text-[#64748B] mt-2">
          <span className={currentStep <= 3 ? "text-[#C5A059] font-semibold" : ""}>
            1. Perfil & Objetivo (Essencial)
          </span>
          <span className={currentStep > 3 ? "text-[#C5A059] font-semibold" : ""}>
            2. Psicografia & Marca (Aprofundado)
          </span>
        </div>
      </div>

      {/* CORPO DO FORMULÁRIO COM ANIMAÇÃO DE ETAPAS */}
      <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl p-6 sm:p-8 shadow-xl min-h-[460px] flex flex-col justify-between">
        <div>
          {/* BLOCO 1: PERFIL DO NEGÓCIO */}
          {currentStep === 1 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">1. Perfil do seu Negócio</h2>
                  <span className="text-[11px] bg-[#C5A059]/10 text-[#C5A059] px-2 py-0.5 rounded font-medium">Obrigatório</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Identificar sua marca nos materiais, na Linkpage e no Mapa Estratégico.</span>
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Nome do Negócio ou Marca *
                  </label>
                  <input
                    type="text"
                    value={answers.project_name || ""}
                    onChange={(e) => handleFieldChange("project_name", e.target.value)}
                    placeholder="Ex: Dra. Mariana Castro ou Studio Alpha"
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Nicho ou Especialidade *
                  </label>
                  <input
                    type="text"
                    value={answers.niche || ""}
                    onChange={(e) => handleFieldChange("niche", e.target.value)}
                    placeholder="Ex: Odontologia Estética, Advocacia Trabalhista, Consultoria"
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Instagram ou Perfil Principal
                  </label>
                  <input
                    type="text"
                    value={answers.expert_instagram || ""}
                    onChange={(e) => handleFieldChange("expert_instagram", e.target.value)}
                    placeholder="Ex: @seunegocio"
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Cidade / Região de Atuação
                  </label>
                  <input
                    type="text"
                    value={answers.city_state || ""}
                    onChange={(e) => handleFieldChange("city_state", e.target.value)}
                    placeholder="Ex: São Paulo - SP ou Atendimento Nacional"
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>
              </div>
            </div>
          )}

          {/* BLOCO 2: OBJETIVO COMERCIAL PRIMÁRIO */}
          {currentStep === 2 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">2. Objetivo Comercial Primário</h2>
                  <span className="text-[11px] bg-[#C5A059]/10 text-[#C5A059] px-2 py-0.5 rounded font-medium">1 Escolha</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Define para onde o tráfego da sua página e a ordem das missões guiarão os clientes.</span>
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {[
                  {
                    id: "gerar_contatos_whatsapp",
                    title: "Levar Conversas para o WhatsApp",
                    desc: "Receber mensagens diretas de potenciais clientes para negociação e fechamento pessoal."
                  },
                  {
                    id: "vender_produto_servico",
                    title: "Apresentar e Vender Oferta",
                    desc: "Estruturar uma página de alta conversão para oferta direta com checkout ou contratação."
                  },
                  {
                    id: "agendar_consultas",
                    title: "Agendar Reuniões / Consultas",
                    desc: "Facilitar agendamentos de horários, diagnósticos ou sessões estratégicas."
                  },
                  {
                    id: "construir_autoridade",
                    title: "Posicionamento e Autoridade",
                    desc: "Apresentar portfólio, provas de autoridade e diferenciais de mercado."
                  }
                ].map((opt) => (
                  <div
                    key={opt.id}
                    onClick={() => handleFieldChange("primary_goal", opt.id)}
                    className={`cursor-pointer rounded-xl p-5 border transition-all ${
                      answers.primary_goal === opt.id
                        ? "bg-[#C5A059]/10 border-[#C5A059] text-white shadow-lg shadow-[#C5A059]/10"
                        : "bg-[#050811] border-[#1E293B] text-[#9CA3AF] hover:border-[#334155]"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-bold text-sm text-[#F8FAFC]">{opt.title}</span>
                      <div
                        className={`w-4 h-4 rounded-full border flex items-center justify-center ${
                          answers.primary_goal === opt.id
                            ? "border-[#C5A059] bg-[#C5A059]"
                            : "border-[#475569]"
                        }`}
                      >
                        {answers.primary_goal === opt.id && <div className="w-1.5 h-1.5 bg-[#050811] rounded-full" />}
                      </div>
                    </div>
                    <p className="text-xs text-[#94A3B8] leading-relaxed">{opt.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* BLOCO 3: OFERTA PRINCIPAL */}
          {currentStep === 3 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">3. Sua Oferta Principal</h2>
                  <span className="text-[11px] bg-[#C5A059]/10 text-[#C5A059] px-2 py-0.5 rounded font-medium">Obrigatório</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Redigir os textos, chamadas e argumentos de conversão focados no que você vende.</span>
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    O que você oferece ou entrega? *
                  </label>
                  <textarea
                    rows={3}
                    value={answers.offer_description || ""}
                    onChange={(e) => handleFieldChange("offer_description", e.target.value)}
                    placeholder="Descreva seu serviço, produto ou programa principal de forma clara..."
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl p-4 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                      Faixa de Preço / Ticket Médio
                    </label>
                    <input
                      type="text"
                      value={answers.ticket_price || ""}
                      onChange={(e) => handleFieldChange("ticket_price", e.target.value)}
                      placeholder="Ex: R$ 500, R$ 2.500 ou 'Sob consulta'"
                      className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                      Principal Dor que Resolve
                    </label>
                    <input
                      type="text"
                      value={answers.problem_solved || ""}
                      onChange={(e) => handleFieldChange("problem_solved", e.target.value)}
                      placeholder="Ex: Falta de tempo, dor física, insegurança jurídica"
                      className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* BLOCO 4: COMPRADOR & DORES */}
          {currentStep === 4 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">4. Quem é o Comprador Ideal?</h2>
                  <span className="text-[11px] bg-[#1E293B] text-[#9CA3AF] px-2 py-0.5 rounded font-medium">Aprofundamento</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Ajustar o tom de voz e os arquétipos psicográficos do seu Mapa Estratégico.</span>
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Perfil do Cliente (Idade, Momento de Vida, Ocupação)
                  </label>
                  <textarea
                    rows={3}
                    value={answers.buyer_audience || ""}
                    onChange={(e) => handleFieldChange("buyer_audience", e.target.value)}
                    placeholder="Ex: Mulheres entre 30 e 50 anos que buscam autocuidado e valorizam atendimento próximo e claro..."
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl p-4 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Quais são as principais dúvidas ou objeções que os clientes trazem?
                  </label>
                  <textarea
                    rows={2}
                    value={answers.voice_objections || ""}
                    onChange={(e) => handleFieldChange("voice_objections", e.target.value)}
                    placeholder="Ex: 'É muito caro?', 'Funciona para o meu caso?', 'Quanto tempo demora?'"
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl p-4 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>
              </div>
            </div>
          )}

          {/* BLOCO 5: DIFERENCIAÇÃO & CONCORRENTES */}
          {currentStep === 5 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">5. Diferencial & Referências de Mercado</h2>
                  <span className="text-[11px] bg-[#1E293B] text-[#9CA3AF] px-2 py-0.5 rounded font-medium">Aprofundamento</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Identificar pontos cegos dos concorrentes e criar seu Mecanismo Único.</span>
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-2">
                    Por que os clientes escolhem você em vez de outros?
                  </label>
                  <textarea
                    rows={3}
                    value={answers.differentiation || ""}
                    onChange={(e) => handleFieldChange("differentiation", e.target.value)}
                    placeholder="Ex: Método exclusivo, agilidade no atendimento, tecnologia própria, acompanhamento próximo..."
                    className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl p-4 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                  />
                </div>

                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider">
                      Concorrentes ou Referências que você acompanha
                    </label>
                    <button
                      type="button"
                      onClick={() => handleFieldChange("competitors_skipped", !answers.competitors_skipped)}
                      className="text-xs text-[#C5A059] hover:underline"
                    >
                      {answers.competitors_skipped ? "Quero informar concorrentes" : "Ainda não tenho concorrentes mapeados"}
                    </button>
                  </div>
                  {!answers.competitors_skipped ? (
                    <input
                      type="text"
                      value={answers.competitors || ""}
                      onChange={(e) => handleFieldChange("competitors", e.target.value)}
                      placeholder="Ex: @concorrente1, @referencia2"
                      className="w-full bg-[#050811] border border-[#334155] focus:border-[#C5A059] rounded-xl px-4 py-3 text-sm text-[#F8FAFC] placeholder-[#475569] focus:outline-none"
                    />
                  ) : (
                    <p className="text-xs text-[#64748B] italic bg-[#050811] p-3 rounded-xl border border-[#1E293B]">
                      Marcado: nossa equipe fará o mapeamento de mercado diretamente nas fontes públicas.
                    </p>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* BLOCO 6: ATIVOS DE MARCA E IMAGENS */}
          {currentStep === 6 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h2 className="text-xl font-bold text-[#F8FAFC]">6. Ativos Visuais e Imagens</h2>
                  <span className="text-[11px] bg-[#1E293B] text-[#9CA3AF] px-2 py-0.5 rounded font-medium">Upload Seguro</span>
                </div>
                <p className="text-xs text-[#9CA3AF] flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-[#C5A059]" />
                  <span>Por que pedimos isso: Personalizar sua página e documentos com sua logomarca ou fotos profissionais.</span>
                </p>
              </div>

              {/* Upload de Logo */}
              <div className="border border-dashed border-[#334155] hover:border-[#C5A059]/60 rounded-xl p-6 text-center bg-[#050811]">
                <div className="w-12 h-12 bg-[#162032] rounded-full flex items-center justify-center mx-auto mb-3 text-[#C5A059]">
                  <Upload className="w-5 h-5" />
                </div>
                <h4 className="text-sm font-semibold text-[#F8FAFC] mb-1">Envie o Logo do seu Negócio</h4>
                <p className="text-xs text-[#64748B] mb-4">PNG transparente, SVG ou JPEG (até 10 MB)</p>
                <label className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#162032] hover:bg-[#1E293B] border border-[#334155] rounded-xl text-xs font-semibold text-[#F8FAFC] cursor-pointer transition-colors">
                  <span>{uploadingAsset ? "Enviando arquivo..." : "Selecionar do Computador"}</span>
                  <input
                    type="file"
                    accept="image/png,image/jpeg,image/webp,image/svg+xml"
                    onChange={(e) => handleFileUpload(e, "logo")}
                    disabled={uploadingAsset}
                    className="hidden"
                  />
                </label>
              </div>

              {/* Lista e Preview dos Ativos Carregados */}
              {brandAssets.length > 0 && (
                <div>
                  <h5 className="text-xs font-semibold text-[#CBD5E1] uppercase tracking-wider mb-3">
                    Arquivos Enviados ({brandAssets.length})
                  </h5>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {brandAssets.map((asset) => (
                      <div key={asset.id} className="bg-[#111827] border border-[#1E293B] rounded-xl p-3 text-center relative group">
                        <div className="h-16 w-full flex items-center justify-center bg-[#050811] rounded-lg mb-2 overflow-hidden">
                          <img
                            src={asset.url}
                            alt={asset.filename}
                            className="max-h-full max-w-full object-contain"
                          />
                        </div>
                        <span className="block text-[11px] text-[#9CA3AF] truncate">{asset.filename}</span>
                        <span className="block text-[10px] text-[#64748B] uppercase">{asset.asset_type}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Autorização de Uso de Imagem */}
              <div className="flex items-start gap-3 bg-[#111827] border border-[#1E293B] p-4 rounded-xl">
                <input
                  type="checkbox"
                  id="rights_auth"
                  checked={rightsAuthorized}
                  onChange={(e) => setRightsAuthorized(e.target.checked)}
                  className="mt-0.5 rounded border-[#334155] text-[#C5A059] focus:ring-[#C5A059]"
                />
                <label htmlFor="rights_auth" className="text-xs text-[#9CA3AF] leading-relaxed cursor-pointer">
                  Declaro que possuo os direitos de uso das imagens/logos fornecidos e autorizo a utilização nos materiais e página do meu projeto.
                </label>
              </div>
            </div>
          )}
        </div>

        {/* CONTROLES DE NAVEGAÇÃO E SALVAMENTO */}
        <div className="mt-8 pt-6 border-t border-[#1E293B] flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            {currentStep > 1 ? (
              <button
                type="button"
                onClick={() => handleStepChange(currentStep - 1)}
                className="px-5 py-2.5 bg-[#162032] hover:bg-[#1E293B] border border-[#334155] text-xs font-semibold text-[#CBD5E1] rounded-xl flex items-center gap-2 transition-colors"
              >
                <ChevronLeft className="w-4 h-4" />
                <span>Voltar</span>
              </button>
            ) : (
              <span className="text-xs text-[#64748B]">Início do alinhamento</span>
            )}
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            {/* Se estiver no Bloco 3 e completou o essencial, oferece destravar imediatamente */}
            {currentStep === 3 && isMinimalComplete && (
              <button
                type="button"
                onClick={handleCompleteMinimal}
                className="w-full sm:w-auto px-5 py-2.5 bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 text-xs font-bold rounded-xl transition-colors flex items-center justify-center gap-2"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>Liberar com o Essencial</span>
              </button>
            )}

            {currentStep < totalSteps ? (
              <button
                type="button"
                onClick={() => handleStepChange(currentStep + 1)}
                className="w-full sm:w-auto px-6 py-2.5 bg-gradient-to-r from-[#C5A059] to-[#E5C378] text-[#050811] text-xs font-bold rounded-xl shadow-lg shadow-[#C5A059]/20 hover:opacity-95 transition-all flex items-center justify-center gap-2"
              >
                <span>Avançar para o Bloco {currentStep + 1}</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            ) : (
              <button
                type="button"
                onClick={handleCompleteMinimal}
                className="w-full sm:w-auto px-8 py-3 bg-gradient-to-r from-[#C5A059] to-[#E5C378] text-[#050811] text-xs font-bold rounded-xl shadow-lg shadow-[#C5A059]/20 hover:opacity-95 transition-all flex items-center justify-center gap-2"
              >
                <span>Concluir Alinhamento Completo</span>
                <ShieldCheck className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
