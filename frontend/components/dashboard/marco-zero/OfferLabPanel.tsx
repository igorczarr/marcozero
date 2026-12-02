"use client";

import React, { useState } from "react";
import {
  Compass,
  Package,
  DollarSign,
  Calculator,
  GitCompare,
  TrendingUp,
  CheckCircle2,
  Clock,
  ArrowRight,
  Copy,
  Check,
  AlertCircle,
  HelpCircle,
  ShieldCheck,
  Layers,
  FileText,
  Sliders,
  Scale,
  RotateCcw,
  CheckCheck,
  ChevronRight,
  Info,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

export interface OfferVersion {
  versionCode: "v1.0" | "v2.0";
  title: string;
  status: "referencia" | "em_teste" | "consolidada";
  changedVariable?: string;
  variableJustification?: string;
  offerName: string;
  targetAudience: string;
  buyingSituation: string;
  coreProblem: string;
  mainBenefit: string;
  deliverables: string[];
  executionProcess: string[];
  estimatedDays: number;
  explicitLimits: string[];
  priceFormatted: string;
  paymentConditions: string;
  warrantyCDC: string;
  ctaNextStep: string;
  faqList: { question: string; answer: string }[];
  marginContributionPct: number;
  marginContributionVal: string;
  hoursToDeliver: number;
  maxMonthlyCapacity: number;
}

export interface VariableOption {
  id: string;
  name: string;
  scope: string;
  impactScore: number;
  effortScore: number;
  riskScore: number;
  isPriorityCandidate?: boolean;
}

interface OfferLabPanelProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

const DEFAULT_V1: OfferVersion = {
  versionCode: "v1.0",
  title: "Versão Atual de Referência (v1.0)",
  status: "referencia",
  offerName: "Estruturação de Posicionamento e Presença Digital Vrtice",
  targetAudience: "Profissionais liberais, consultores e prestadores de serviços qualificados",
  buyingSituation: "Quando percebem que atraem curiosos de baixo ticket ou têm dificuldade em explicar o valor real da sua entrega.",
  coreProblem: "Falta de clareza na proposta de valor, mensagens dispersas e ausência de um fluxo comercial estruturado.",
  mainBenefit: "Posicionamento soberano, Link Page autoral de alta conversão e mensagens comerciais validadas em 30 dias.",
  deliverables: [
    "Dossiê Completo de Posicionamento Estratégico e Narrativa Soberana",
    "Link Page Autoral exclusiva configurada com domínio próprio",
    "Manual de Respostas Comerciais com 10 roteiros padronizados",
    "Sessão de alinhamento e homologação operacional direta",
  ],
  executionProcess: [
    "Semana 1: Diagnóstico e Voz do Cliente",
    "Semana 2: Arquitetura da Mensagem e Posicionamento",
    "Semana 3: Configuração da Link Page e Ponto de Conversão",
    "Semana 4: Alinhamento Comercial e Homologação",
  ],
  estimatedDays: 30,
  explicitLimits: [
    "Não inclui tráfego pago ou compra de anúncios de mídia",
    "Não inclui postagens operacionais diárias em redes sociais",
    "Não inclui produção de fotos ou vídeos presenciais",
  ],
  priceFormatted: "R$ 3.600",
  paymentConditions: "À vista com 5% de desconto ou em até 3x sem juros de R$ 1.200",
  warrantyCDC: "Garantia legal de 7 dias (Art. 49 CDC) + compromisso operacional de alinhamento até homologação",
  ctaNextStep: "Preenchimento do Briefing de Alinhamento e confirmação da data de início",
  faqList: [
    {
      question: "O que acontece se eu precisar de mais alterações após o prazo?",
      answer: "Cada etapa possui uma rodada formal de alinhamento com até 2 revisões completas inclusas no escopo.",
    },
    {
      question: "Preciso ter conhecimento técnico para operar a Link Page?",
      answer: "Não. A Link Page é entregue totalmente configurada e com manual simples de atualização sem código.",
    },
    {
      question: "Qual o tempo de dedicação semanal exigido de mim?",
      answer: "Apenas 45 a 60 minutos por semana para responder perguntas-chave e validar os entregáveis consolidados.",
    },
  ],
  marginContributionPct: 62,
  marginContributionVal: "R$ 2.232",
  hoursToDeliver: 18,
  maxMonthlyCapacity: 4,
};

const DEFAULT_V2: OfferVersion = {
  versionCode: "v2.0",
  title: "Versão Alternativa em Avaliação (v2.0)",
  status: "em_teste",
  changedVariable: "Enquadramento dos Entregáveis + Opção de Entrada Facilitada",
  variableJustification: "No Mês 7, 30% das perdas ocorreram por hesitação no ticket total à vista. A versão 2.0 testa desmembrar em módulo essencial de entrada com parcelamento estendido em 6x, mantendo a margem de contribuição saudável.",
  offerName: "Programa de Posicionamento e Conversão Comercial Vrtice (v2.0)",
  targetAudience: "Profissionais liberais, consultores e prestadores de serviços qualificados",
  buyingSituation: "Quando percebem que atraem curiosos de baixo ticket ou têm dificuldade em explicar o valor real da sua entrega.",
  coreProblem: "Falta de clareza na proposta de valor, mensagens dispersas e ausência de um fluxo comercial estruturado.",
  mainBenefit: "Posicionamento soberano, Link Page autoral de alta conversão e mensagens comerciais validadas com início imediato.",
  deliverables: [
    "Módulo 1 (Essencial): Dossiê de Posicionamento e Link Page Autoral",
    "Módulo 2 (Comercial): Manual de Respostas Comerciais e Roteiros de Triagem",
    "Módulo 3 (Acompanhamento): 30 dias de suporte guiado pós-lançamento",
    "Add-on Opcional: Treinamento de atendimento para equipe ou secretária",
  ],
  executionProcess: [
    "Fase I: Diagnóstico e Ficha da Oferta (Dias 1 a 7)",
    "Fase II: Link Page e Ativação Visual (Dias 8 a 15)",
    "Fase III: Roteiros Comerciais e Homologação (Dias 16 a 22)",
    "Fase IV: Suporte e Acompanhamento de primeiras conversas (Dias 23 a 30)",
  ],
  estimatedDays: 30,
  explicitLimits: [
    "Não inclui tráfego pago ou compra de anúncios de mídia",
    "Não inclui postagens operacionais diárias em redes sociais",
    "Treinamento de secretária é item opcional (Add-on com valor avulso)",
  ],
  priceFormatted: "R$ 3.800",
  paymentConditions: "Entrada de R$ 800 + 5x de R$ 600 no cartão de crédito ou boleto bancário",
  warrantyCDC: "Garantia legal de 7 dias (Art. 49 CDC) + revisão de alinhamento em cada fase",
  ctaNextStep: "Conversa de alinhamento de 15 minutos pelo WhatsApp para reservar o cronograma do mês",
  faqList: [
    {
      question: "Posso contratar apenas o Módulo de Posicionamento?",
      answer: "Sim, disponibilizamos o Módulo Essencial como porta de entrada por R$ 2.200 caso prefira validar a primeira fase antes.",
    },
    {
      question: "O parcelamento em 6x tem juros?",
      answer: "Não, as taxas de parcelamento já foram absorvidas na composição da oferta para garantir previsibilidade ao seu fluxo de caixa.",
    },
    {
      question: "Qual o tempo de dedicação semanal exigido de mim?",
      answer: "Cerca de 45 minutos semanais divididos em checagens objetivas no WhatsApp.",
    },
  ],
  marginContributionPct: 65,
  marginContributionVal: "R$ 2.470",
  hoursToDeliver: 16,
  maxMonthlyCapacity: 5,
};

const TEST_VARIABLES: VariableOption[] = [
  {
    id: "enquadramento",
    name: "1. Enquadramento de Valor",
    scope: "Forma de explicar o problema resolvido e os resultados sem jargões abstratos.",
    impactScore: 8,
    effortScore: 4,
    riskScore: 2,
    isPriorityCandidate: true,
  },
  {
    id: "composicao",
    name: "2. Composição de Entregáveis",
    scope: "Remover itens pouco valorizados e destacar os 3 entregáveis essenciais da transformação.",
    impactScore: 8,
    effortScore: 5,
    riskScore: 3,
    isPriorityCandidate: true,
  },
  {
    id: "pacote",
    name: "3. Arquitetura do Pacote",
    scope: "Mudar de oferta única fechada para formato modular com Add-ons opcionais.",
    impactScore: 7,
    effortScore: 6,
    riskScore: 4,
  },
  {
    id: "bonus",
    name: "4. Bônus de Alta Utilidade",
    scope: "Incluir ativo complementar de baixo custo operacional e alto alívio perceptível.",
    impactScore: 6,
    effortScore: 3,
    riskScore: 3,
  },
  {
    id: "garantia",
    name: "5. Garantia Viável (CDC)",
    scope: "Formalizar o compromisso operacional e prazos legais sem promessas irrealistas.",
    impactScore: 7,
    effortScore: 2,
    riskScore: 2,
  },
  {
    id: "entrada",
    name: "6. Produto de Entrada",
    scope: "Criar uma etapa inicial menor de diagnóstico pago para clientes hesitantes.",
    impactScore: 8,
    effortScore: 7,
    riskScore: 5,
  },
  {
    id: "preco",
    name: "7. Preço & Parcelamento",
    scope: "Facilitar condições de parcelamento ou reancorar o valor na perda de não resolver.",
    impactScore: 9,
    effortScore: 4,
    riskScore: 4,
    isPriorityCandidate: true,
  },
];

export function OfferLabPanel({
  brandName = "Vrtice",
  primaryOffer = "Estruturação de Posicionamento e Presença Digital",
  buyerSituation = "busca de clareza comercial, precificação sustentável e eliminação de atritos",
}: OfferLabPanelProps) {
  const [activeArea, setActiveArea] = useState<"ficha" | "viabilidade" | "experimento" | "decisao">("ficha");
  const [selectedVersion, setSelectedVersion] = useState<"v1.0" | "v2.0" | "compare">("compare");
  const [copiedSection, setCopiedSection] = useState<string | null>(null);

  // Financial Simulator State
  const [simPrice, setSimPrice] = useState<number>(3800);
  const [simDirectCosts, setSimDirectCosts] = useState<number>(350); // ferramentas, taxas diretas
  const [simTaxPct, setSimTaxPct] = useState<number>(6); // Simples Nacional / MEI
  const [simGatewayPct, setSimGatewayPct] = useState<number>(4.5); // Taxa de parcelamento / gateway
  const [simOwnerLaborHours, setSimOwnerLaborHours] = useState<number>(16);
  const [simOwnerHourRate, setSimOwnerHourRate] = useState<number>(50); // Remuneração justa da hora
  const [simMonthlyMaxUnits, setSimMonthlyMaxUnits] = useState<number>(5);

  // Calculated Financial Metrics
  const calculatedTaxVal = (simPrice * simTaxPct) / 100;
  const calculatedGatewayVal = (simPrice * simGatewayPct) / 100;
  const calculatedOwnerLabor = simOwnerLaborHours * simOwnerHourRate;
  const totalVariableCosts = simDirectCosts + calculatedTaxVal + calculatedGatewayVal + calculatedOwnerLabor;
  const marginContributionVal = simPrice - totalVariableCosts;
  const marginContributionPct = Math.round((marginContributionVal / (simPrice || 1)) * 100);
  const totalPotentialRevenue = simPrice * simMonthlyMaxUnits;
  const totalPotentialContribution = marginContributionVal * simMonthlyMaxUnits;

  // Decision State
  const [decisionState, setDecisionState] = useState<"manter" | "ajustar" | "reverter" | "continuar">("manter");
  const [decisionNote, setDecisionNote] = useState<string>(
    "A versão 2.0 apresentou redução nas dúvidas de escopo e as condições em 6x aumentaram a taxa de aceite de propostas de 20% para 45%, mantendo margem de contribuição superior a 60%."
  );

  const handleCopyText = (text: string, sectionKey: string) => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(text);
      setCopiedSection(sectionKey);
      setTimeout(() => setCopiedSection(null), 2000);
    }
  };

  return (
    <Panel className="space-y-6">
      {/* Cabeçalho do Laboratório de Ofertas */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[var(--mz-card-border)]">
        <div>
          <Eyebrow>Marco Zero · Mês 08</Eyebrow>
          <h3 className="text-xl font-bold text-[var(--mz-text)] mt-1 flex items-center gap-2">
            Laboratório de Ofertas & Formação de Preço
            <Badge tone="gold">Art. 30 e 31 CDC Compliant</Badge>
          </h3>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            Alinhamento entre valor percebido, viabilidade financeira e capacidade operacional para <strong className="text-[var(--mz-text)]">{brandName}</strong>.
          </p>
        </div>

        {/* Seletor de Áreas do Painel */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] overflow-x-auto">
          <button
            type="button"
            onClick={() => setActiveArea("ficha")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "ficha"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Package className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            1. Ficha da Oferta & Versões
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("viabilidade")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "viabilidade"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Calculator className="w-3.5 h-3.5" />
            2. Viabilidade & Margem
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("experimento")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "experimento"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Sliders className="w-3.5 h-3.5" />
            3. Experimento & Teste
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("decisao")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "decisao"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <CheckCheck className="w-3.5 h-3.5" />
            4. Decisão & Transição M09
          </button>
        </div>
      </div>

      {/* Cockpit com os 4 Cards de Topo do Laboratório */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Hipótese Comercial
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">01</span>
            <Badge tone="gold">Definida</Badge>
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">Parcelamento em 6x + Add-on</p>
        </div>

        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Versões Documentadas
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">02</span>
            <GitCompare className="w-4 h-4 text-[var(--mz-gold-text)]" />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">v1.0 (Referência) vs v2.0 (Teste)</p>
        </div>

        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Teste em Execução
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">05</span>
            <Badge tone="steel">Compradores</Badge>
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">Avaliação de campo ativa</p>
        </div>

        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Margem de Contribuição
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-gold-text)]">{marginContributionPct}%</span>
            <DollarSign className="w-4 h-4 text-[var(--mz-gold-text)]" />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">R$ {marginContributionVal.toLocaleString("pt-BR")} líquidos/venda</p>
        </div>
      </div>

      {/* ÁREA 1: FICHA DA OFERTA & COMPARADOR DE VERSÕES */}
      {activeArea === "ficha" && (
        <div className="space-y-5">
          {/* Sub-toolbar de Seleção de Versão */}
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)]">
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setSelectedVersion("compare")}
                className={`px-3 py-1.5 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                  selectedVersion === "compare"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                <GitCompare className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                Comparar Lado a Lado (v1.0 vs v2.0)
              </button>
              <button
                type="button"
                onClick={() => setSelectedVersion("v1.0")}
                className={`px-3 py-1.5 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                  selectedVersion === "v1.0"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                Ficha v1.0 (Referência)
              </button>
              <button
                type="button"
                onClick={() => setSelectedVersion("v2.0")}
                className={`px-3 py-1.5 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                  selectedVersion === "v2.0"
                    ? "bg-[var(--mz-gold)] text-black shadow-sm"
                    : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
                }`}
              >
                Ficha v2.0 (Versão em Teste)
              </button>
            </div>

            <span className="text-[11px] text-[var(--mz-muted)]">
              12 Elementos Obrigatórios + FAQ de Transparência (CDC Arts. 30 e 31)
            </span>
          </div>

          {/* Comparador Lado a Lado */}
          {selectedVersion === "compare" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* Card v1.0 */}
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-4">
                <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)]">
                  <div>
                    <Badge tone="steel">Versão 1.0 (Referência)</Badge>
                    <h4 className="text-sm font-bold text-[var(--mz-text)] mt-1">{DEFAULT_V1.offerName}</h4>
                  </div>
                  <span className="text-base font-bold text-[var(--mz-text)]">{DEFAULT_V1.priceFormatted}</span>
                </div>

                <div className="space-y-3 text-xs">
                  <div>
                    <span className="font-bold text-[var(--mz-gold-text)] block">Público & Situação:</span>
                    <p className="text-[var(--mz-muted)] mt-0.5">{DEFAULT_V1.targetAudience}</p>
                    <p className="text-[var(--mz-muted)] italic mt-0.5">{DEFAULT_V1.buyingSituation}</p>
                  </div>

                  <div>
                    <span className="font-bold text-[var(--mz-gold-text)] block">Entregáveis Essenciais:</span>
                    <ul className="list-disc pl-4 space-y-1 text-[var(--mz-text)] mt-1">
                      {DEFAULT_V1.deliverables.map((d, i) => (
                        <li key={i}>{d}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                    <span className="font-bold text-[var(--mz-rose-text)] block text-[11px]">
                      O que NÃO está incluso (Limites de Escopo):
                    </span>
                    <ul className="list-disc pl-4 space-y-0.5 text-[var(--mz-muted)] text-[11px]">
                      {DEFAULT_V1.explicitLimits.map((l, i) => (
                        <li key={i}>{l}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="pt-2 border-t border-[var(--mz-rule)] flex items-center justify-between text-[11px]">
                    <span className="text-[var(--mz-muted)]">Condição: {DEFAULT_V1.paymentConditions}</span>
                    <span className="font-semibold text-[var(--mz-gold-text)]">Margem: {DEFAULT_V1.marginContributionPct}%</span>
                  </div>
                </div>
              </div>

              {/* Card v2.0 */}
              <div className="p-4 rounded-2xl bg-[var(--mz-gold-soft)]/20 border border-[var(--mz-gold)]/50 space-y-4">
                <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-gold)]/30">
                  <div>
                    <div className="flex items-center gap-1.5">
                      <Badge tone="gold">Versão 2.0 (Em Avaliação)</Badge>
                      <span className="text-[10px] font-bold text-[var(--mz-gold-text)]">Variável em Teste</span>
                    </div>
                    <h4 className="text-sm font-bold text-[var(--mz-text)] mt-1">{DEFAULT_V2.offerName}</h4>
                  </div>
                  <span className="text-base font-bold text-[var(--mz-gold-text)]">{DEFAULT_V2.priceFormatted}</span>
                </div>

                <div className="space-y-3 text-xs">
                  <div className="p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-gold)]/40 text-[11px]">
                    <strong className="text-[var(--mz-gold-text)]">O que mudou:</strong> {DEFAULT_V2.changedVariable}
                    <p className="text-[var(--mz-muted)] mt-1">{DEFAULT_V2.variableJustification}</p>
                  </div>

                  <div>
                    <span className="font-bold text-[var(--mz-gold-text)] block">Entregáveis Modulares & Add-ons:</span>
                    <ul className="list-disc pl-4 space-y-1 text-[var(--mz-text)] mt-1">
                      {DEFAULT_V2.deliverables.map((d, i) => (
                        <li key={i}>{d}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                    <span className="font-bold text-[var(--mz-rose-text)] block text-[11px]">
                      O que NÃO está incluso (Limites de Escopo):
                    </span>
                    <ul className="list-disc pl-4 space-y-0.5 text-[var(--mz-muted)] text-[11px]">
                      {DEFAULT_V2.explicitLimits.map((l, i) => (
                        <li key={i}>{l}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="pt-2 border-t border-[var(--mz-gold)]/30 flex items-center justify-between text-[11px]">
                    <span className="text-[var(--mz-muted)]">Condição: {DEFAULT_V2.paymentConditions}</span>
                    <span className="font-bold text-[var(--mz-gold-text)]">Margem: {DEFAULT_V2.marginContributionPct}% (+3%)</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Visualização da Ficha Completa (quando selecionado v1.0 ou v2.0) */}
          {selectedVersion !== "compare" && (
            (() => {
              const currentOffer = selectedVersion === "v1.0" ? DEFAULT_V1 : DEFAULT_V2;

              return (
                <div className="p-5 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-4">
                  <div className="flex items-start justify-between gap-3 pb-3 border-b border-[var(--mz-rule)]">
                    <div>
                      <Badge tone={selectedVersion === "v2.0" ? "gold" : "steel"}>
                        Ficha Comercial Definitiva · {currentOffer.versionCode}
                      </Badge>
                      <h4 className="text-base font-bold text-[var(--mz-text)] mt-1.5">{currentOffer.offerName}</h4>
                      <p className="text-xs text-[var(--mz-muted)]">{currentOffer.mainBenefit}</p>
                    </div>

                    <button
                      type="button"
                      onClick={() =>
                        handleCopyText(
                          `${currentOffer.offerName}\n\nPreço: ${currentOffer.priceFormatted} (${currentOffer.paymentConditions})\n\nEntregáveis:\n${currentOffer.deliverables.map((d) => `• ${d}`).join("\n")}\n\nLimites de escopo (O que não está incluso):\n${currentOffer.explicitLimits.map((l) => `• ${l}`).join("\n")}\n\nPróximo passo: ${currentOffer.ctaNextStep}`,
                          "full_card"
                        )
                      }
                      className="px-3 py-1.5 text-xs rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-bold hover:brightness-110 transition-all cursor-pointer flex items-center gap-1.5 shrink-0"
                    >
                      {copiedSection === "full_card" ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-black" />
                          Copiado!
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          Copiar Ficha Comercial
                        </>
                      )}
                    </button>
                  </div>

                  {/* Grid com os 12 Elementos */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                    <div className="space-y-3">
                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-gold-text)] block">1. Público & Situação de Compra</span>
                        <p className="text-[var(--mz-text)]">{currentOffer.targetAudience}</p>
                        <p className="text-[var(--mz-muted)] italic mt-1">{currentOffer.buyingSituation}</p>
                      </div>

                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-gold-text)] block">2. Entregáveis Essenciais ({currentOffer.deliverables.length})</span>
                        <ul className="list-disc pl-4 space-y-1 text-[var(--mz-text)] mt-1">
                          {currentOffer.deliverables.map((d, i) => (
                            <li key={i}>{d}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-gold-text)] block">3. Processo de Execução em Fases</span>
                        <ul className="space-y-1 text-[var(--mz-muted)] mt-1">
                          {currentOffer.executionProcess.map((p, i) => (
                            <li key={i} className="flex items-center gap-1.5">
                              <ChevronRight className="w-3 h-3 text-[var(--mz-gold-text)]" />
                              {p}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    <div className="space-y-3">
                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-rose-text)] block">4. O que NÃO está incluso (Proteção de Escopo)</span>
                        <ul className="list-disc pl-4 space-y-0.5 text-[var(--mz-muted)] mt-1">
                          {currentOffer.explicitLimits.map((l, i) => (
                            <li key={i}>{l}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-gold-text)] block">5. Condições Financeiras & Garantia</span>
                        <div className="flex items-baseline justify-between pt-1">
                          <span className="text-lg font-bold text-[var(--mz-text)]">{currentOffer.priceFormatted}</span>
                          <span className="text-[11px] text-[var(--mz-muted)]">{currentOffer.paymentConditions}</span>
                        </div>
                        <p className="text-[11px] text-[var(--mz-muted)] pt-1">{currentOffer.warrantyCDC}</p>
                      </div>

                      <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                        <span className="font-bold text-[var(--mz-gold-text)] block">6. Próximo Passo Esperado (CTA)</span>
                        <p className="text-[var(--mz-text)] font-semibold">{currentOffer.ctaNextStep}</p>
                      </div>
                    </div>
                  </div>

                  {/* FAQ de Transparência */}
                  <div className="pt-3 border-t border-[var(--mz-rule)] space-y-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                      FAQ de Transparência Comercial (Objeções Recorrentes Resolvidas)
                    </span>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                      {currentOffer.faqList.map((faq, i) => (
                        <div key={i} className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1 text-xs">
                          <p className="font-bold text-[var(--mz-text)]">{faq.question}</p>
                          <p className="text-[var(--mz-muted)] text-[11px] leading-relaxed">{faq.answer}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              );
            })()
          )}
        </div>
      )}

      {/* ÁREA 2: SIMULADOR DE VIABILIDADE FINANCEIRA & MARGEM */}
      {activeArea === "viabilidade" && (
        <div className="space-y-5">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <Calculator className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Simulador de Margem de Contribuição & Capacidade Operacional
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                Fórmula Sebrae: <strong>Margem de Contribuição = Receita Bruta - Custos e Despesas Variáveis</strong>. Este simulador considera a remuneração pelo trabalho do próprio empreendedor para evitar a ilusão de que o tempo dedicado é gratuito.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
            {/* Controles do Simulador (7 Colunas) */}
            <div className="lg:col-span-7 p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-4">
              <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                Parâmetros Econômicos da Oferta
              </h5>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Preço de Venda / Ticket (R$)
                  </label>
                  <input
                    type="number"
                    value={simPrice}
                    onChange={(e) => setSimPrice(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Custos Diretos da Entrega (R$)
                  </label>
                  <input
                    type="number"
                    value={simDirectCosts}
                    onChange={(e) => setSimDirectCosts(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    placeholder="Ferramentas, terceiros, frete"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Impostos Aplicáveis (%)
                  </label>
                  <input
                    type="number"
                    step="0.5"
                    value={simTaxPct}
                    onChange={(e) => setSimTaxPct(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Taxas de Gateway / Cartão (%)
                  </label>
                  <input
                    type="number"
                    step="0.5"
                    value={simGatewayPct}
                    onChange={(e) => setSimGatewayPct(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Horas de Execução por Projeto
                  </label>
                  <input
                    type="number"
                    value={simOwnerLaborHours}
                    onChange={(e) => setSimOwnerLaborHours(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Remuneração da sua Hora (R$/h)
                  </label>
                  <input
                    type="number"
                    value={simOwnerHourRate}
                    onChange={(e) => setSimOwnerHourRate(Number(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>
              </div>

              <div className="pt-2 border-t border-[var(--mz-rule)]">
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                  Capacidade Máxima de Entregas por Mês (sem sobrecarga)
                </label>
                <input
                  type="number"
                  value={simMonthlyMaxUnits}
                  onChange={(e) => setSimMonthlyMaxUnits(Number(e.target.value) || 1)}
                  className="w-32 px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>
            </div>

            {/* Painel de Resultados Calculados (5 Colunas) */}
            <div className="lg:col-span-5 p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] space-y-4">
              <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                Diagnóstico de Viabilidade Econômica
              </h5>

              <div className="space-y-2 text-xs">
                <div className="flex justify-between py-1 border-b border-[var(--mz-rule)]">
                  <span className="text-[var(--mz-muted)]">Receita Bruta:</span>
                  <span className="font-bold text-[var(--mz-text)]">R$ {simPrice.toLocaleString("pt-BR")}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-[var(--mz-rule)]">
                  <span className="text-[var(--mz-muted)]">Impostos ({simTaxPct}%):</span>
                  <span className="text-[var(--mz-rose-text)]">- R$ {calculatedTaxVal.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-[var(--mz-rule)]">
                  <span className="text-[var(--mz-muted)]">Taxas de Meio de Pagamento ({simGatewayPct}%):</span>
                  <span className="text-[var(--mz-rose-text)]">- R$ {calculatedGatewayVal.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-[var(--mz-rule)]">
                  <span className="text-[var(--mz-muted)]">Custos Diretos & Ferramentas:</span>
                  <span className="text-[var(--mz-rose-text)]">- R$ {simDirectCosts.toLocaleString("pt-BR")}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-[var(--mz-rule)]">
                  <span className="text-[var(--mz-muted)]">Remuneração do seu Trabalho ({simOwnerLaborHours}h × R${simOwnerHourRate}):</span>
                  <span className="text-[var(--mz-gold-text)]">- R$ {calculatedOwnerLabor.toLocaleString("pt-BR")}</span>
                </div>

                <div className="pt-2 flex justify-between items-baseline">
                  <span className="font-bold text-[var(--mz-text)]">Margem de Contribuição Líquida:</span>
                  <span className="text-lg font-bold text-[var(--mz-gold-text)]">
                    R$ {marginContributionVal.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ({marginContributionPct}%)
                  </span>
                </div>
              </div>

              {/* Potencial Mensal na Capacidade Máxima */}
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1.5 text-xs">
                <span className="font-bold text-[var(--mz-text)] block">
                  Cenário Mensal na Capacidade ({simMonthlyMaxUnits} entregas):
                </span>
                <div className="flex justify-between text-[11px] text-[var(--mz-muted)]">
                  <span>Faturamento Mensal Máximo:</span>
                  <strong className="text-[var(--mz-text)]">R$ {totalPotentialRevenue.toLocaleString("pt-BR")}</strong>
                </div>
                <div className="flex justify-between text-[11px] text-[var(--mz-muted)]">
                  <span>Contribuição Total para Custos Fixos:</span>
                  <strong className="text-[var(--mz-gold-text)]">R$ {totalPotentialContribution.toLocaleString("pt-BR")}</strong>
                </div>
                <div className="flex justify-between text-[11px] text-[var(--mz-muted)]">
                  <span>Carga Total de Trabalho Mensal:</span>
                  <strong className="text-[var(--mz-text)]">{simOwnerLaborHours * simMonthlyMaxUnits} horas/mês</strong>
                </div>
              </div>

              {/* Parecer Sóbrio */}
              <div
                className={`p-3 rounded-xl border text-xs space-y-1 ${
                  marginContributionPct >= 50
                    ? "bg-[var(--mz-gold-soft)]/20 border-[var(--mz-gold)]/40 text-[var(--mz-gold-text)]"
                    : "bg-[var(--mz-rose-soft)]/20 border-[var(--mz-rose)]/40 text-[var(--mz-rose-text)]"
                }`}
              >
                <div className="flex items-center gap-1.5 font-bold">
                  {marginContributionPct >= 50 ? (
                    <CheckCircle2 className="w-4 h-4" />
                  ) : (
                    <AlertCircle className="w-4 h-4" />
                  )}
                  {marginContributionPct >= 50 ? "Viabilidade Econômica Saudável" : "Margem em Nível Crítico"}
                </div>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  {marginContributionPct >= 50
                    ? "A oferta cobre com folga os custos diretos, remunera o seu trabalho por hora e deixa margem expressiva para cobrir despesas fixas e reinvestimento."
                    : "Atenção: Margem inferior a 50% após custos e trabalho próprio. Avalie enxugar custos diretos, aumentar o ticket ou reduzir as horas de execução na entrega."}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ÁREA 3: EXPERIMENTO COMERCIAL & MATRIZ DE VARIÁVEIS */}
      {activeArea === "experimento" && (
        <div className="space-y-5">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <Sliders className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Matriz de Seleção da Variável de Teste & Registro de Campo
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                Princípio fundamental do Mês 8: <strong>isolar uma única variável</strong> para teste. Não altere preço, entregáveis, bônus e apresentação ao mesmo tempo, pois isso impediria saber o que causou o resultado.
              </p>
            </div>
          </div>

          {/* Matriz das 7 Variáveis de Teste */}
          <div className="space-y-3">
            <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-muted)]">
              Matriz Heurística das 7 Variáveis Comerciais
            </h5>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {TEST_VARIABLES.map((v) => (
                <div
                  key={v.id}
                  className={`p-3.5 rounded-xl border space-y-2 transition-all ${
                    v.isPriorityCandidate
                      ? "bg-[var(--mz-gold-soft)]/15 border-[var(--mz-gold)]/40 shadow-sm"
                      : "bg-[var(--mz-subtle)] border-[var(--mz-card-border)]"
                  }`}
                >
                  <div className="flex items-center justify-between gap-1.5">
                    <h6 className="text-xs font-bold text-[var(--mz-text)]">{v.name}</h6>
                    {v.isPriorityCandidate && <Badge tone="gold">Recomendada</Badge>}
                  </div>

                  <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">{v.scope}</p>

                  <div className="pt-2 flex items-center justify-between border-t border-[var(--mz-rule)] text-[10px] text-[var(--mz-muted)]">
                    <span>Impacto: {v.impactScore}/10</span>
                    <span>Esforço: {v.effortScore}/10</span>
                    <span>Risco: {v.riskScore}/10</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Registro do Teste com Compradores Reais */}
          <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-3">
            <div className="flex items-center justify-between">
              <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                Registro de Campo: 5 Apresentações com a Versão Alternativa
              </h5>
              <Badge tone="steel">Amostra Qualitativa</Badge>
            </div>

            <div className="space-y-2 text-xs">
              {[
                {
                  contact: "Dra. Paula Vianna (Clínica de Estética)",
                  reaction: "Compreendeu a divisão em módulos. Optou pela contratação completa em 6x de R$ 600.",
                  status: "Proposta Aceita",
                  tone: "gold",
                },
                {
                  contact: "Bruno Alencar (Escritório de Consultoria)",
                  reaction: "Perguntou sobre o escopo do Add-on de equipe. Avançou para proposta formal.",
                  status: "Em Proposta",
                  tone: "steel",
                },
                {
                  contact: "Tatiana Rezende (Nutrição Funcional)",
                  reaction: "Sem dúvidas sobre o escopo. Solicitou início para a segunda quinzena.",
                  status: "Proposta Aceita",
                  tone: "gold",
                },
                {
                  contact: "Rodrigo Meirelles (E-commerce de Roupas)",
                  reaction: "Buscava agência de tráfego diário. Rejeitado pelo filtro 'Para quem NÃO é'.",
                  status: "Recusa Qualificada",
                  tone: "rose",
                },
                {
                  contact: "Camila Guimarães (Psicologia Clínica)",
                  reaction: "Avaliando parcelamento em 6x. Retorno agendado para sexta-feira.",
                  status: "Em Decisão",
                  tone: "steel",
                },
              ].map((row, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col sm:flex-row sm:items-center justify-between gap-2"
                >
                  <div className="space-y-0.5">
                    <span className="font-bold text-[var(--mz-text)] block">{row.contact}</span>
                    <p className="text-[11px] text-[var(--mz-muted)]">{row.reaction}</p>
                  </div>
                  <Badge tone={row.tone as any}>{row.status}</Badge>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ÁREA 4: MATRIZ DECISÓRIA & TRANSIÇÃO PARA O MÊS 09 */}
      {activeArea === "decisao" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <CheckCheck className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Consolidação Soberana & Passagem de Bastão para o Mês 09
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                O Mês 8 não termina com palpites: termina com a escolha formal entre <strong>Manter</strong>, <strong>Ajustar</strong>, <strong>Reverter</strong> ou <strong>Continuar Testando</strong>, e a formalização da Oferta v2.0 para alimentar a retenção no Mês 9.
              </p>
            </div>
          </div>

          {/* Seleção Soberana das 4 Decisões */}
          <div className="space-y-3">
            <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-muted)]">
              Escolha Soberana da Decisão Comercial
            </h5>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {[
                {
                  key: "manter",
                  label: "1. Manter Versão 2.0",
                  desc: "A mudança apresentou sinais comerciais favoráveis e preservou a margem e capacidade de entrega.",
                },
                {
                  key: "ajustar",
                  label: "2. Ajustar Configuração",
                  desc: "A hipótese é boa, mas o pacote ou o preço ainda precisam de pequenos ajustes finos.",
                },
                {
                  key: "reverter",
                  label: "3. Reverter para v1.0",
                  desc: "A alteração gerou sobrecarga operacional, reduziu a margem ou não foi bem recebida.",
                },
                {
                  key: "continuar",
                  label: "4. Continuar Testando",
                  desc: "O volume de interações ainda é pequeno para tomar uma decisão definitiva.",
                },
              ].map((opt) => (
                <button
                  key={opt.key}
                  type="button"
                  onClick={() => setDecisionState(opt.key as any)}
                  className={`p-3.5 rounded-xl border text-left space-y-1.5 transition-all cursor-pointer ${
                    decisionState === opt.key
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-gold)] shadow-sm"
                      : "bg-[var(--mz-subtle)] border-[var(--mz-card-border)] hover:border-[var(--mz-gold)]/40"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold">{opt.label}</span>
                    {decisionState === opt.key && <Check className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />}
                  </div>
                  <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">{opt.desc}</p>
                </button>
              ))}
            </div>

            <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1.5">
              <label className="block text-[11px] font-bold text-[var(--mz-muted)]">
                Justificativa Estratégica da Decisão Documentada:
              </label>
              <textarea
                rows={2}
                value={decisionNote}
                onChange={(e) => setDecisionNote(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
              />
            </div>
          </div>

          {/* O que NÃO Fazer (Checklist de Integridade) */}
          <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-2.5">
            <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-rose-text)] flex items-center gap-1.5">
              <AlertCircle className="w-3.5 h-3.5" />
              Diretrizes de Integridade Comercial (O que NÃO fazer)
            </h5>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs text-[var(--mz-muted)]">
              <p>• <strong>Não dar desconto permanente no susto:</strong> preserve a margem e ofereça alternativas de escopo.</p>
              <p>• <strong>Não criar falsa escassez:</strong> evite contadores artificiais ou vagas inventadas.</p>
              <p>• <strong>Não inventar bônus sem valor:</strong> todo adicional deve ter utilidade real e custo coberto.</p>
              <p>• <strong>Não alterar várias variáveis juntas:</strong> o aprendizado exige testes controlados.</p>
              <p>• <strong>Não vender além da capacidade:</strong> prazos estourados destroem o pós-venda.</p>
              <p>• <strong>Não esconder taxas ou limites:</strong> transparência prévia é exigência legal do CDC.</p>
            </div>
          </div>

          {/* Conexão com o Mês 9 (Retenção, Recompra e Indicação) */}
          <div className="p-4 rounded-2xl bg-[var(--mz-gold-soft)]/20 border border-[var(--mz-gold)]/40 space-y-2.5">
            <div className="flex items-center gap-2">
              <ArrowRight className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <h5 className="text-sm font-bold text-[var(--mz-gold-text)]">
                Passagem de Bastão para o Mês 09 (Retenção, Recompra e Indicação)
              </h5>
            </div>
            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
              Com a <strong>Oferta v2.0 consolidada</strong>, o Mês 8 entrega 4 insumos fundamentais para o Mês 9:
              <br />
              1. <strong>Expectativas exatas contratadas:</strong> o que foi prometido para ser rigorosamente cumprido na entrega.
              <br />
              2. <strong>Primeiro marco de alívio:</strong> o momento em que o cliente percebe o primeiro grande resultado do serviço.
              <br />
              3. <strong>Oportunidades de continuidade legítima:</strong> manutenções, ciclos seguintes ou planos de acompanhamento sem forçar assinaturas artificiais.
              <br />
              4. <strong>Momento ideal de indicação:</strong> o momento exato em que o cliente satisfeito aceita indicar parceiros espontaneamente.
            </p>
          </div>
        </div>
      )}
    </Panel>
  );
}
