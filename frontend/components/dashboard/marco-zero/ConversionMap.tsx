"use client";

import React, { useState } from "react";
import {
  ArrowRight,
  CheckCircle2,
  Clock,
  ExternalLink,
  ChevronRight,
  Info,
  GitBranch,
  AlertCircle,
  HelpCircle,
  Layers,
  TrendingUp,
  Sliders,
  History,
  ShieldCheck,
  FileText,
  UserCheck,
  Zap,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

export interface JourneyStage {
  id: string;
  stepNumber: number;
  name: string;
  buyerAction: string;
  channelOrAsset: string;
  measuredEvent: string;
  observedFriction: string;
  status: "otimizado" | "em_observacao" | "atrito_critico";
}

export interface FrictionItem {
  id: string;
  category: "compreensao" | "informacao" | "esforco" | "navegacao" | "funcionamento" | "continuidade";
  categoryLabel: string;
  title: string;
  description: string;
  severity: "critica" | "moderada" | "leve";
  isPrimaryBottleneck: boolean;
  evidence: string;
}

export interface InterventionHypothesis {
  bottleneckTitle: string;
  category: string;
  hypothesisStatement: string;
  previousVersion: {
    description: string;
    flow: string;
    estimatedFriction: string;
  };
  currentVersion: {
    description: string;
    flow: string;
    estimatedAdvancement: string;
  };
  activationDate: string;
  authorRole: string;
  singleInterventionRuleConfirmed: boolean;
}

export interface DiagnosticSignal {
  id: string;
  signalPattern: string;
  likelyDiagnosis: string;
  affectedFriction: string;
  recommendedFocus: string;
}

interface ConversionMapProps {
  brandName?: string;
  buyerSituation?: string;
  primaryOffer?: string;
  initialPriorityAction?: string;
}

const DEFAULT_STAGES: JourneyStage[] = [
  {
    id: "stage-1",
    stepNumber: 1,
    name: "Descoberta & Origem",
    buyerAction: "Busca por solução ou clica em link de recomendação/perfil.",
    channelOrAsset: "Canal Primário (Google Maps / Busca ou Instagram)",
    measuredEvent: "Visitas qualificadas à porta de entrada (utm_source padronizada)",
    observedFriction: "Volume estável de pessoas elegíveis chegando com intenção real",
    status: "otimizado",
  },
  {
    id: "stage-2",
    stepNumber: 2,
    name: "Chegada & Avaliação",
    buyerAction: "Lê a proposta de valor, analisa para quem é e o que recebe.",
    channelOrAsset: "Link Page / Página de Destino do Vrtice",
    measuredEvent: "Tempo de permanência e visualização da seção da oferta",
    observedFriction: "Hesitação ao entender se atende sua situação específica",
    status: "em_observacao",
  },
  {
    id: "stage-3",
    stepNumber: 3,
    name: "Ação Comercial & Contato",
    buyerAction: "Clica no CTA prioritário para iniciar conversa ou reserva.",
    channelOrAsset: "Botão WhatsApp direto com mensagem pré-preenchida",
    measuredEvent: "Clique no botão de contato (generate_lead sem expor dados pessoais)",
    observedFriction: "Gargalo prioritário identificado: mensagem fria ou dúvida sobre resposta",
    status: "atrito_critico",
  },
  {
    id: "stage-4",
    stepNumber: 4,
    name: "Diálogo & Triagem",
    buyerAction: "Envia a mensagem e recebe o primeiro alinhamento operacional.",
    channelOrAsset: "Atendimento no WhatsApp com pergunta de triagem em 1 passo",
    measuredEvent: "Conversas que respondem à pergunta de qualificação (qualify_lead)",
    observedFriction: "Tempo de resposta precisa ser inferior a 1 hora em horário comercial",
    status: "em_observacao",
  },
  {
    id: "stage-5",
    stepNumber: 5,
    name: "Decisão & Fechamento",
    buyerAction: "Confirma a contratação, agenda a sessão ou adquire a solução.",
    channelOrAsset: "Link de pagamento seguro ou confirmação formal",
    measuredEvent: "Ação comercial concluída e cliente integrado",
    observedFriction: "Dúvidas residuais sobre garantia e segurança (fronteira Mês 6)",
    status: "em_observacao",
  },
];

const DEFAULT_FRICTIONS: FrictionItem[] = [
  {
    id: "fric-1",
    category: "compreensao",
    categoryLabel: "Compreensão",
    title: "Proposta de valor não expressa de imediato quem se beneficia",
    description: "O visitante demora mais de 5 segundos para entender se a solução serve para a situação urgente dele.",
    severity: "moderada",
    isPrimaryBottleneck: false,
    evidence: "Comentários em mensagens anteriores perguntando: 'Vocês atendem o meu caso?'",
  },
  {
    id: "fric-2",
    category: "informacao",
    categoryLabel: "Informação",
    title: "Omissão de modelo de atendimento e expectativa de prazo",
    description: "O cliente hesita antes de clicar porque não sabe se é online ou presencial, nem quanto tempo leva para começar.",
    severity: "moderada",
    isPrimaryBottleneck: false,
    evidence: "Dúvida repetida em 3 de 5 conversas comerciais recentes.",
  },
  {
    id: "fric-3",
    category: "esforco",
    categoryLabel: "Esforço",
    title: "Barreira de entrada: formulário excessivo antes de falar com especialista",
    description: "Gargalo prioritário escolhido: exigir 7 campos obrigatórios gerava desistência antes do primeiro contato.",
    severity: "critica",
    isPrimaryBottleneck: true,
    evidence: "85% das pessoas que clicavam no botão abandonavam sem concluir o formulário.",
  },
  {
    id: "fric-4",
    category: "navegacao",
    categoryLabel: "Navegação",
    title: "Botão com alvo de toque reduzido no mobile",
    description: "Em telas de smartphones menores, o CTA ficava muito próximo ao rodapé com toque impreciso.",
    severity: "leve",
    isPrimaryBottleneck: false,
    evidence: "Testado em 2 aparelhos compactos; corrigido padding mínimo de 48px.",
  },
  {
    id: "fric-5",
    category: "funcionamento",
    categoryLabel: "Funcionamento",
    title: "Mensagem do WhatsApp com quebras de linha com erro de codificação",
    description: "Parâmetro de texto com caracteres especiais gerava mensagem cortada em certos navegadores.",
    severity: "critica",
    isPrimaryBottleneck: false,
    evidence: "Corrigido com encodeURIComponent e teste direto em Android e iOS.",
  },
  {
    id: "fric-6",
    category: "continuidade",
    categoryLabel: "Continuidade",
    title: "Diálogo comercial sem roteiro de triagem ágil",
    description: "Cliente mandava mensagem e ficava esperando sem clareza sobre o próximo passo de atendimento.",
    severity: "moderada",
    isPrimaryBottleneck: false,
    evidence: "Tempo de resposta inicial reduzido com resposta rápida cadastrada.",
  },
];

const DEFAULT_SIGNALS: DiagnosticSignal[] = [
  {
    id: "sig-1",
    signalPattern: "Muitas visitas qualificadas, mas quase nenhum clique no CTA",
    likelyDiagnosis: "Problema na proposta de valor ou na relevância do argumento. O visitante não se sente motivado a agir.",
    affectedFriction: "Compreensão / Informação",
    recommendedFocus: "Ajustar headline, clareza do público elegível e contraste do botão.",
  },
  {
    id: "sig-2",
    signalPattern: "Muitos cliques no CTA, mas abandono antes de enviar a mensagem/formulário",
    likelyDiagnosis: "Barreira de esforço ou intimidação técnica. O fluxo pede dados em excesso ou falha em carregar.",
    affectedFriction: "Esforço / Navegação / Funcionamento",
    recommendedFocus: "Substituir por WhatsApp direto ou formulário de 2 campos essenciais.",
  },
  {
    id: "sig-3",
    signalPattern: "Mensagens iniciadas no WhatsApp, mas cliente silencia após a primeira resposta",
    likelyDiagnosis: "Atendimento inicial demorado, frio ou agressivo demais. Falta de acolhimento imediato.",
    affectedFriction: "Continuidade",
    recommendedFocus: "Instalar roteiro de 1 pergunta de triagem contextual com resposta em até 30 min.",
  },
  {
    id: "sig-4",
    signalPattern: "Compradores repetem exatamente a mesma dúvida antes de decidir",
    likelyDiagnosis: "Informação essencial ausente na etapa anterior. O cliente gasta energia tirando dúvidas básicas.",
    affectedFriction: "Informação",
    recommendedFocus: "Adicionar a resposta a essa dúvida diretamente antes do botão de ação.",
  },
  {
    id: "sig-5",
    signalPattern: "Cliente solicita proposta/orçamento, mas some na hora do pagamento",
    likelyDiagnosis: "Incerteza sobre entrega, risco percebido ou atrito na forma de pagamento (Fronteira com Mês 6).",
    affectedFriction: "Confiança & Provas",
    recommendedFocus: "Apresentar garantia, casos de clientes similares e condições claras.",
  },
  {
    id: "sig-6",
    signalPattern: "Taxa de avanço excelente (> 15%), mas volume total insuficiente",
    likelyDiagnosis: "A conversão está saudável; o gargalo real está no volume de descoberta e distribuição (Fronteira com Mês 4).",
    affectedFriction: "Distribuição",
    recommendedFocus: "Manter a página estável e intensificar a circulação no canal primário.",
  },
];

const SEVERITY_BADGES: Record<string, { label: string; tone: "muted" | "gold" | "steel" }> = {
  critica: { label: "Atrito Crítico", tone: "gold" },
  moderada: { label: "Atrito Moderado", tone: "steel" },
  leve: { label: "Atrito Leve", tone: "muted" },
};

export function ConversionMap({
  brandName = "sua marca",
  buyerSituation = "busca de solução com previsibilidade e clareza",
  primaryOffer = "sua oferta principal",
  initialPriorityAction = "Conversa comercial direta com triagem no WhatsApp",
}: ConversionMapProps) {
  const [activeArea, setActiveArea] = useState<"jornada" | "friccoes" | "intervencao" | "diagnostico">("jornada");
  const [stages] = useState<JourneyStage[]>(DEFAULT_STAGES);
  const [frictions, setFrictions] = useState<FrictionItem[]>(DEFAULT_FRICTIONS);
  const [selectedBottleneckId, setSelectedBottleneckId] = useState<string>("fric-3");
  const [filterCategory, setFilterCategory] = useState<string>("todas");

  // Interactive Calculator State
  const [visitorsCount, setVisitorsCount] = useState<number>(120);
  const [conversionsCount, setConversionsCount] = useState<number>(14);
  const [cycleDecision, setCycleDecision] = useState<"manter" | "corrigir" | "testar" | "inconclusivo">("manter");

  const primaryBottleneck = frictions.find((f) => f.id === selectedBottleneckId) || frictions[2];

  const advanceRate = visitorsCount > 0 ? ((conversionsCount / visitorsCount) * 100).toFixed(1) : "0.0";

  const handleSetPrimaryBottleneck = (id: string) => {
    setSelectedBottleneckId(id);
    setFrictions((prev) =>
      prev.map((item) => ({
        ...item,
        isPrimaryBottleneck: item.id === id,
      }))
    );
  };

  const filteredFrictions =
    filterCategory === "todas"
      ? frictions
      : frictions.filter((f) => f.category === filterCategory);

  return (
    <Panel className="space-y-6">
      {/* Cabeçalho do Mapa de Conversão */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[var(--mz-card-border)]">
        <div>
          <Eyebrow>Marco Zero · Mês 05</Eyebrow>
          <h3 className="text-xl font-bold text-[var(--mz-text)] mt-1 flex items-center gap-2">
            Mapa de Conversão do Negócio
            <Badge tone="gold">1 Intervenção Prioritária</Badge>
          </h3>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            Diagnóstico comportamental, eliminação de atritos e conexão entre descoberta e fechamento comercial para <strong className="text-[var(--mz-text)]">{brandName}</strong>.
          </p>
        </div>

        {/* Seletor de Áreas do Mapa */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] overflow-x-auto">
          <button
            type="button"
            onClick={() => setActiveArea("jornada")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "jornada"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            1. Jornada Atual
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("friccoes")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "friccoes"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <AlertCircle className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            2. Fricções & Gargalo
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("intervencao")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "intervencao"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <GitBranch className="w-3.5 h-3.5" />
            3. Intervenção & Histórico
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("diagnostico")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "diagnostico"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <TrendingUp className="w-3.5 h-3.5" />
            4. Sinais & Decisão
          </button>
        </div>
      </div>

      {/* ÁREA 1: JORNADA ATUAL DO COMPRADOR */}
      {activeArea === "jornada" && (
        <div className="space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)]">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="text-xs font-semibold text-[var(--mz-text)]">
                Ação Comercial Prioritária: <strong className="text-[var(--mz-gold-text)]">{initialPriorityAction}</strong>
              </span>
            </div>
            <span className="text-[11px] text-[var(--mz-muted)]">
              5 etapas mapeadas entre descoberta e compra
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
            {stages.map((stage) => {
              const isBottleneckStage = stage.status === "atrito_critico";
              return (
                <div
                  key={stage.id}
                  className={`p-3.5 rounded-xl border transition-all flex flex-col justify-between ${
                    isBottleneckStage
                      ? "bg-[var(--mz-gold-subtle)] border-[var(--mz-gold-border)] ring-1 ring-[var(--mz-gold-border)]"
                      : "bg-[var(--mz-card-bg)] border-[var(--mz-card-border)]"
                  }`}
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="w-5 h-5 rounded-full bg-[var(--mz-subtle)] text-[10px] font-bold text-[var(--mz-muted)] flex items-center justify-center border border-[var(--mz-card-border)]">
                        {stage.stepNumber}
                      </span>
                      <Badge
                        tone={
                          stage.status === "otimizado"
                            ? "steel"
                            : stage.status === "atrito_critico"
                            ? "gold"
                            : "muted"
                        }
                      >
                        {stage.status === "otimizado"
                          ? "Estável"
                          : stage.status === "atrito_critico"
                          ? "Gargalo"
                          : "Monitorado"}
                      </Badge>
                    </div>

                    <h4 className="text-xs font-bold text-[var(--mz-text)]">{stage.name}</h4>

                    <div className="space-y-1.5 text-[11px]">
                      <div>
                        <span className="text-[10px] uppercase font-bold text-[var(--mz-muted)] block">
                          Comportamento:
                        </span>
                        <p className="text-[var(--mz-text)] leading-snug">{stage.buyerAction}</p>
                      </div>

                      <div>
                        <span className="text-[10px] uppercase font-bold text-[var(--mz-muted)] block">
                          Canal / Ponto:
                        </span>
                        <p className="text-[var(--mz-gold-text)] font-medium leading-snug">
                          {stage.channelOrAsset}
                        </p>
                      </div>

                      <div>
                        <span className="text-[10px] uppercase font-bold text-[var(--mz-muted)] block">
                          Métrica Observada:
                        </span>
                        <p className="text-[var(--mz-muted)] leading-snug">{stage.measuredEvent}</p>
                      </div>
                    </div>
                  </div>

                  <div className="mt-3 pt-2 border-t border-[var(--mz-card-border)] text-[10px] text-[var(--mz-muted)]">
                    <strong className="text-[var(--mz-text)] block mb-0.5">Diagnóstico:</strong>
                    {stage.observedFriction}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] flex items-start gap-2.5 text-xs text-[var(--mz-muted)]">
            <Info className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <p>
              <strong className="text-[var(--mz-text)]">Regra de ouro da jornada:</strong> Não tente consertar as cinco etapas ao mesmo tempo. Escolha a passagem onde a maior parte dos compradores qualificados desiste e concentre sua atenção nesta única fronteira durante as próximas duas semanas.
            </p>
          </div>
        </div>
      )}

      {/* ÁREA 2: FRICÇÕES & GARGALOS */}
      {activeArea === "friccoes" && (
        <div className="space-y-4">
          {/* Filtro por categoria */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)]">
            <span className="text-xs font-bold text-[var(--mz-text)]">
              6 Categorias de Fricção do Comprador
            </span>
            <div className="flex flex-wrap gap-1.5">
              {["todas", "compreensao", "informacao", "esforco", "navegacao", "funcionamento", "continuidade"].map(
                (cat) => (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => setFilterCategory(cat)}
                    className={`px-2.5 py-1 text-[11px] rounded-lg font-medium transition-all cursor-pointer capitalize ${
                      filterCategory === cat
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-bold shadow-xs"
                        : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                    }`}
                  >
                    {cat === "todas" ? "Todas" : cat}
                  </button>
                )
              )}
            </div>
          </div>

          {/* Lista de Fricções com Seletor do Gargalo Prioritário */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {filteredFrictions.map((fric) => {
              const isSelected = fric.id === selectedBottleneckId;
              return (
                <div
                  key={fric.id}
                  className={`p-4 rounded-xl border transition-all flex flex-col justify-between ${
                    isSelected
                      ? "bg-[var(--mz-gold-subtle)] border-[var(--mz-gold-border)] shadow-sm"
                      : "bg-[var(--mz-card-bg)] border-[var(--mz-card-border)] hover:border-[var(--mz-gold-border)]"
                  }`}
                >
                  <div className="space-y-2.5">
                    <div className="flex items-center justify-between gap-2">
                      <Badge tone={SEVERITY_BADGES[fric.severity].tone}>
                        {SEVERITY_BADGES[fric.severity].label}
                      </Badge>
                      <span className="text-[11px] font-semibold text-[var(--mz-gold-text)]">
                        {fric.categoryLabel}
                      </span>
                    </div>

                    <h4 className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                      {fric.title}
                    </h4>

                    <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                      {fric.description}
                    </p>

                    <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[11px]">
                      <strong className="text-[var(--mz-text)] block mb-0.5">Evidência Observada:</strong>
                      <span className="text-[var(--mz-muted)]">{fric.evidence}</span>
                    </div>
                  </div>

                  <div className="mt-4 pt-3 border-t border-[var(--mz-card-border)] flex items-center justify-between">
                    {isSelected ? (
                      <div className="flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)]">
                        <CheckCircle2 className="w-4 h-4" />
                        Gargalo Prioritário Selecionado
                      </div>
                    ) : (
                      <button
                        type="button"
                        onClick={() => handleSetPrimaryBottleneck(fric.id)}
                        className="text-xs font-bold text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer flex items-center gap-1"
                      >
                        Priorizar este gargalo
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ÁREA 3: INTERVENÇÃO & HISTÓRICO DE VERSÕES */}
      {activeArea === "intervencao" && (
        <div className="space-y-5">
          {/* Card da Hipótese de Intervenção */}
          <div className="p-4 sm:p-5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <GitBranch className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Experimento Central: Intervenção no Gargalo de Entrada
                </h4>
              </div>
              <Badge tone="gold">Disciplina de Intervenção Única</Badge>
            </div>

            <div className="p-3.5 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs space-y-2">
              <div className="text-[var(--mz-gold-text)] font-semibold">
                Hipótese Estruturada:
              </div>
              <p className="text-[var(--mz-text)] leading-relaxed font-medium">
                “Acreditamos que substituindo o formulário longo de 7 campos por um botão direto para WhatsApp com mensagem contextual pronta e 1 pergunta de triagem, reduziremos o abandono imediato e aumentaremos a taxa de avanço de contatos qualificados de 1,2% para mais de 8%.”
              </p>
              <div className="text-[11px] text-[var(--mz-muted)] pt-1 border-t border-[var(--mz-card-border)]">
                Foco estrito: Apenas o mecanismo de contato e a primeira mensagem foram modificados. Preço, proposta e canal permaneceram intocados para isolar a causa.
              </div>
            </div>

            {/* Comparativo Visual: Versão Anterior vs. Versão Atual */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs pt-1">
              {/* Versão Anterior */}
              <div className="p-3.5 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold text-[var(--mz-muted)] uppercase">
                    Versão 1.0 (Anterior)
                  </span>
                  <Badge tone="muted">Descontinuada</Badge>
                </div>
                <h5 className="font-bold text-[var(--mz-text)]">Formulário Tradicional com 7 Campos</h5>
                <p className="text-[var(--mz-muted)] text-[11px] leading-relaxed">
                  Exigia nome, telefone, e-mail, faturamento estimado, tempo de mercado, objetivo e relato aberto antes de qualquer interação humana.
                </p>
                <div className="p-2 rounded bg-[var(--mz-subtle)] text-[11px] text-[var(--mz-muted)]">
                  <strong>Resultado histórico:</strong> 85% de desistência ao visualizar a quantidade de campos.
                </div>
              </div>

              {/* Versão Atual */}
              <div className="p-3.5 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-gold-border)] space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold text-[var(--mz-gold-text)] uppercase">
                    Versão 2.0 (Ativa)
                  </span>
                  <Badge tone="gold">Em Validação</Badge>
                </div>
                <h5 className="font-bold text-[var(--mz-text)]">WhatsApp Direto + 1 Pergunta de Triagem</h5>
                <p className="text-[var(--mz-text)] text-[11px] leading-relaxed">
                  Toque único abre conversa comercial com texto preenchido: <em>&quot;Olá! Quero entender como funciona a oferta do Vrtice para o meu negócio.&quot;</em>
                </p>
                <div className="p-2 rounded bg-[var(--mz-gold-subtle)] text-[11px] text-[var(--mz-gold-text)]">
                  <strong>Resultado atual:</strong> Redução drástica da hesitação; resposta média do cliente em menos de 3 minutos.
                </div>
              </div>
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pt-2 text-[11px] text-[var(--mz-muted)]">
              <span>Ativação registrada na Semana 19 · Atualizado pelo Estrategista</span>
              <span className="text-[var(--mz-gold-text)] font-medium">Protocolo de QA mobile concluído</span>
            </div>
          </div>
        </div>
      )}

      {/* ÁREA 4: SINAIS DE ABANDONO & DECISÃO DE CICLO */}
      {activeArea === "diagnostico" && (
        <div className="space-y-5">
          {/* Simulador da Taxa de Avanço */}
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Cálculo Operacional da Taxa de Avanço
                </h4>
                <p className="text-xs text-[var(--mz-muted)]">
                  Fórmula: (Ações Comerciais Concluídas ÷ Pessoas na Etapa Elegível) × 100
                </p>
              </div>
              <div className="text-right">
                <span className="text-2xl font-bold text-[var(--mz-gold-text)]">
                  {advanceRate}%
                </span>
                <span className="text-[11px] text-[var(--mz-muted)] block">Taxa de Avanço</span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
              <div>
                <label className="text-xs font-semibold text-[var(--mz-text)] block mb-1">
                  Pessoas que chegaram à etapa elegível:
                </label>
                <input
                  type="number"
                  min="1"
                  value={visitorsCount}
                  onChange={(e) => setVisitorsCount(Math.max(1, parseInt(e.target.value) || 1))}
                  className="w-full px-3 py-2 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[var(--mz-text)] block mb-1">
                  Ações comerciais concluídas (mensagens/contatos):
                </label>
                <input
                  type="number"
                  min="0"
                  value={conversionsCount}
                  onChange={(e) => setConversionsCount(Math.max(0, parseInt(e.target.value) || 0))}
                  className="w-full px-3 py-2 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>
            </div>
          </div>

          {/* Matriz de Sinais vs. Diagnósticos */}
          <div className="space-y-3">
            <h4 className="text-xs font-bold text-[var(--mz-text)] uppercase tracking-wider">
              Matriz de Leitura de Sinais de Abandono
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {DEFAULT_SIGNALS.map((sig) => (
                <div
                  key={sig.id}
                  className="p-3.5 rounded-xl bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-2 text-xs"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                      Sinal Observado
                    </span>
                    <Badge tone="steel">{sig.affectedFriction}</Badge>
                  </div>
                  <h5 className="font-bold text-[var(--mz-text)] leading-snug">
                    {sig.signalPattern}
                  </h5>
                  <p className="text-[var(--mz-muted)] text-[11px] leading-relaxed">
                    <strong className="text-[var(--mz-text)]">Diagnóstico Provável:</strong> {sig.likelyDiagnosis}
                  </p>
                  <div className="p-2 rounded bg-[var(--mz-subtle)] text-[11px] text-[var(--mz-gold-text)] font-medium">
                    <strong>Foco Recomendado:</strong> {sig.recommendedFocus}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Decisão do Ciclo e Passagem para Mês 6 */}
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Decisão ao Final do Mês 5 & Preparação do Mês 6
                </h4>
              </div>
              <div className="flex items-center gap-1.5">
                {(["manter", "corrigir", "testar", "inconclusivo"] as const).map((dec) => (
                  <button
                    key={dec}
                    type="button"
                    onClick={() => setCycleDecision(dec)}
                    className={`px-2.5 py-1 text-[11px] rounded-lg font-bold transition-all cursor-pointer capitalize ${
                      cycleDecision === dec
                        ? "bg-[var(--mz-gold)] text-black shadow-xs"
                        : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                    }`}
                  >
                    {dec}
                  </button>
                ))}
              </div>
            </div>

            <p className="text-xs text-[var(--mz-text)] leading-relaxed">
              {cycleDecision === "manter" &&
                "A taxa de avanço foi comprovada e o atrito de entrada resolvido. O caminho comercial está límpido. O negócio está pronto para o Mês 6: Confiança e Provas (depoimentos, casos reais e garantias)."}
              {cycleDecision === "corrigir" &&
                "Identificado um atrito residual no diálogo comercial. Ajustar a pergunta de triagem nos próximos 3 dias mantendo as outras variáveis intactas."}
              {cycleDecision === "testar" &&
                "Volume de visitantes elegíveis ainda moderado. Manter a medição por mais 7 dias antes de declarar a taxa de avanço consolidada."}
              {cycleDecision === "inconclusivo" &&
                "Tráfego insuficiente para tirar conclusões sobre a conversão. Intensificar a distribuição no canal prioritário do Mês 4 antes de alterar a página."}
            </p>

            <div className="pt-2 border-t border-[var(--mz-card-border)] flex items-start gap-2 text-[11px] text-[var(--mz-muted)]">
              <Info className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
              <span>
                <strong>Inventário para Mês 6:</strong> As dúvidas levantadas pelos compradores que hesitaram por medo ou desconfiança serão tratadas no Mês 6 com ativos de autoridade, provas e garantias tangíveis.
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Nota Metodológica de Sobriedade */}
      <div className="flex items-start gap-2.5 p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs text-[var(--mz-muted)]">
        <Info className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-[var(--mz-text)] font-semibold">Diretriz de Conversão Ética:</strong> Reduzir atrito não significa manipular ou esconder informações para forçar cliques falsos. Uma boa conversão torna a decisão natural, respeita o tempo do comprador e assegura que apenas clientes genuinamente elegíveis avancem para a negociação.
        </p>
      </div>
    </Panel>
  );
}
