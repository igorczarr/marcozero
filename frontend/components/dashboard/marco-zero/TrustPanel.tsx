"use client";

import React, { useState } from "react";
import {
  ShieldCheck,
  CheckCircle2,
  Clock,
  ExternalLink,
  ChevronRight,
  Info,
  Layers,
  AlertCircle,
  FileText,
  Lock,
  Scale,
  HelpCircle,
  UserCheck,
  Eye,
  BookOpen,
  Filter,
  Check,
  Copy,
  GitBranch,
  ArrowRight,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

export interface TrustDimensionItem {
  id: string;
  dimension: "adequacao" | "competencia" | "execucao" | "resultado" | "seguranca" | "credibilidade";
  dimensionLabel: string;
  buyerQuestion: string;
  businessDoubt: string;
  recommendedProof: string;
  status: "respondida" | "em_construcao" | "lacuna_aberta";
}

export interface EvidenceRecord {
  id: string;
  title: string;
  category: "capacidade" | "processo" | "resultado" | "terceiros" | "seguranca";
  categoryLabel: string;
  whatItShows: string;
  originFactual: string;
  supportedClaim: string;
  productionDate: string;
  requiredContext: string;
  authorizationStatus: "autorizado_escrito" | "anonimizado" | "pendente";
  usageStatus: "pronta_para_uso" | "precisa_validacao" | "nao_publicar";
}

interface TrustPanelProps {
  brandName?: string;
  buyerSituation?: string;
  primaryOffer?: string;
  priorityDecisionPoint?: string;
}

const DEFAULT_DIMENSIONS: TrustDimensionItem[] = [
  {
    id: "dim-1",
    dimension: "adequacao",
    dimensionLabel: "Adequação",
    buyerQuestion: "Isso realmente serve para a minha situação e momento atual?",
    businessDoubt: "O cliente hesita porque não sabe se o escopo atende negócios do porte ou nicho dele.",
    recommendedProof: "Seção explícita 'Para quem é / Para quem não é' e estudo de caso de perfil similar.",
    status: "respondida",
  },
  {
    id: "dim-2",
    dimension: "competencia",
    dimensionLabel: "Competência",
    buyerQuestion: "Essa empresa realmente sabe fazer o que promete?",
    businessDoubt: "Incerteza se a equipe domina a técnica ou se é apenas discurso publicitário.",
    recommendedProof: "Demonstração técnica em vídeo/portfólio e certificações verificáveis.",
    status: "respondida",
  },
  {
    id: "dim-3",
    dimension: "execucao",
    dimensionLabel: "Execução",
    buyerQuestion: "Como exatamente o trabalho será realizado no dia a dia?",
    businessDoubt: "Medo do desconhecido: o cliente não sabe quais serão as etapas pós-fechamento nem o esforço exigido dele.",
    recommendedProof: "Mapa do processo em 4 passos e cronograma detalhado de entregas no FAQ.",
    status: "respondida",
  },
  {
    id: "dim-4",
    dimension: "resultado",
    dimensionLabel: "Resultado",
    buyerQuestion: "O que posso esperar realisticamente sem promessas mágicas?",
    businessDoubt: "Receio de frustração por promessas exageradas comuns no mercado.",
    recommendedProof: "Estudo de caso em 5 partes com métricas sóbrias e relato das condições reais.",
    status: "respondida",
  },
  {
    id: "dim-5",
    dimension: "seguranca",
    dimensionLabel: "Segurança",
    buyerQuestion: "O que acontece se algo der errado, atrasar ou não funcionar?",
    businessDoubt: "Dúvida sobre suporte pós-entrega, política de cancelamento ou garantia aplicável.",
    recommendedProof: "Política de suporte clara, termos de cancelamento e compromisso formal no FAQ.",
    status: "em_construcao",
  },
  {
    id: "dim-6",
    dimension: "credibilidade",
    dimensionLabel: "Credibilidade",
    buyerQuestion: "Por que devo acreditar nessa empresa em vez das alternativas?",
    businessDoubt: "Comparação com concorrentes mais antigos ou opções de preço mais baixo.",
    recommendedProof: "Avaliações genuínas no Google Maps e depoimentos autorizados por escrito.",
    status: "lacuna_aberta",
  },
];

const DEFAULT_EVIDENCES: EvidenceRecord[] = [
  {
    id: "ev-1",
    title: "Estudo de Caso: Reestruturação de Atendimento Comercial",
    category: "resultado",
    categoryLabel: "Prova de Resultado",
    whatItShows: "Capacidade de reduzir o tempo de resposta de 4h para 12 minutos e qualificar 8 novos contratos em 30 dias.",
    originFactual: "Histórico de atendimento de cliente real atendido no 3º trimestre.",
    supportedClaim: "Processo comprovado que organiza o fluxo de resposta comercial sem contratação de software caro.",
    productionDate: "Outubro de 2026",
    requiredContext: "Implementação realizada com dedicação direta do gestor nas duas primeiras semanas.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "pronta_para_uso",
  },
  {
    id: "ev-2",
    title: "Demonstração Técnica: Bastidores da Estruturação",
    category: "capacidade",
    categoryLabel: "Prova de Capacidade",
    whatItShows: "Padrão de organização visual, método de triagem e acabamento dos pontos de contato do Vrtice.",
    originFactual: "Gravação de tela e fotos de alta resolução do ambiente de trabalho.",
    supportedClaim: "Metodologia proprietária executada com rigor e atenção aos detalhes técnicos.",
    productionDate: "Outubro de 2026",
    requiredContext: "Demonstração contextualizada com áudio explicativo sem efeitos ilusórios.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "pronta_para_uso",
  },
  {
    id: "ev-3",
    title: "Documentação do Método Operacional em 4 Fases",
    category: "processo",
    categoryLabel: "Prova de Processo",
    whatItShows: "Etapas transparentes do que acontece assim que o cliente confirma a contratação.",
    originFactual: "Playbook interno da empresa com cronograma e papéis definidos.",
    supportedClaim: "Previsibilidade total pós-compra: o cliente sabe o que receberá a cada semana.",
    productionDate: "Novembro de 2026",
    requiredContext: "Aplicável ao escopo contratado da oferta principal.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "pronta_para_uso",
  },
  {
    id: "ev-4",
    title: "Avaliações Genuínas no Perfil do Google",
    category: "terceiros",
    categoryLabel: "Prova de Terceiros",
    whatItShows: "Comentários espontâneos de clientes destacando a pontualidade e o suporte da equipe.",
    originFactual: "Perfil oficial da empresa verificado no Google com histórico de 6 meses.",
    supportedClaim: "Reconhecimento espontâneo de clientes que vivenciaram a experiência completa.",
    productionDate: "Setembro–Outubro de 2026",
    requiredContext: "Sem oferta de incentivos, brindes ou seleção unilateral de notas.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "pronta_para_uso",
  },
  {
    id: "ev-5",
    title: "Política de Suporte e Garantia Legal (CDC)",
    category: "seguranca",
    categoryLabel: "Prova de Segurança",
    whatItShows: "Condições claras de revisão em até 7 dias e suporte operacional pós-entrega.",
    originFactual: "Termos contratuais revisados conforme o Código de Defesa do Consumidor.",
    supportedClaim: "Relação comercial protegida por regras transparentes e sem letras miúdas enganosas.",
    productionDate: "Novembro de 2026",
    requiredContext: "Válido para todas as contratações ativas.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "pronta_para_uso",
  },
  {
    id: "ev-6",
    title: "Relato de Cliente em Transição de Carreira",
    category: "resultado",
    categoryLabel: "Prova de Resultado",
    whatItShows: "Organização da presença digital de profissional autônomo com primeiros contatos em 15 dias.",
    originFactual: "Entrevista de feedback pós-atendimento realizada em canal privado.",
    supportedClaim: "Facilidade de adoção por empreendedores que operam sem equipe dedicada.",
    productionDate: "Outubro de 2026",
    requiredContext: "Aguardando assinatura do termo formal de autorização de imagem.",
    authorizationStatus: "pendente",
    usageStatus: "precisa_validacao",
  },
  {
    id: "ev-7",
    title: "Certificação Técnica em Estratégia de Conteúdo",
    category: "capacidade",
    categoryLabel: "Prova de Capacidade",
    whatItShows: "Qualificação formal do estrategista responsável na metodologia aplicada.",
    originFactual: "Certificado institucional emitido com código verificável.",
    supportedClaim: "Fundamentação teórica e técnica aplicada aos projetos dos clientes.",
    productionDate: "2025",
    requiredContext: "Demonstra qualificação do profissional, mas não substitui a prova de entrega.",
    authorizationStatus: "autorizado_escrito",
    usageStatus: "precisa_validacao",
  },
  {
    id: "ev-8",
    title: "Captura Informal de Mensagem de WhatsApp sem Contexto",
    category: "terceiros",
    categoryLabel: "Prova de Terceiros",
    whatItShows: "Elogio pontual de cliente sem identificação da situação ou do serviço prestado.",
    originFactual: "Print de conversa de WhatsApp particular sem dados de data ou autorização.",
    supportedClaim: "Afirmação genérica de que 'o serviço é nota 10'.",
    productionDate: "Data indefinida",
    requiredContext: "Não possui consentimento por escrito e fere as diretrizes do CONAR.",
    authorizationStatus: "pendente",
    usageStatus: "nao_publicar",
  },
];

const DIMENSION_STATUS_BADGES: Record<string, { label: string; tone: "gold" | "steel" | "muted" | "rose" }> = {
  respondida: { label: "Prova Ativa", tone: "gold" },
  em_construcao: { label: "Em Construção", tone: "steel" },
  lacuna_aberta: { label: "Lacuna Aberta", tone: "muted" },
};

const USAGE_STATUS_BADGES: Record<string, { label: string; tone: "gold" | "steel" | "muted" | "rose" }> = {
  pronta_para_uso: { label: "Pronta p/ Uso", tone: "gold" },
  precisa_validacao: { label: "Requer Validação", tone: "steel" },
  nao_publicar: { label: "Não Publicar", tone: "rose" },
};

export function TrustPanel({
  brandName = "sua marca",
  buyerSituation = "busca de segurança e comprovação prévia",
  primaryOffer = "sua oferta principal",
  priorityDecisionPoint = "Página da oferta e momento anterior ao envio da proposta comercial",
}: TrustPanelProps) {
  const [activeArea, setActiveArea] = useState<"diagnostico" | "biblioteca" | "ativos" | "validacao">("diagnostico");
  const [dimensions] = useState<TrustDimensionItem[]>(DEFAULT_DIMENSIONS);
  const [evidences, setEvidences] = useState<EvidenceRecord[]>(DEFAULT_EVIDENCES);
  const [filterCategory, setFilterCategory] = useState<string>("todas");
  const [filterStatus, setFilterStatus] = useState<string>("todas");
  const [selectedEvidenceId, setSelectedEvidenceId] = useState<string>("ev-1");

  // Operational counts for the Trust Cockpit
  const totalEvidences = evidences.length;
  const validatedEvidences = evidences.filter((e) => e.usageStatus === "pronta_para_uso").length;
  const inValidationEvidences = evidences.filter((e) => e.usageStatus === "precisa_validacao").length;
  const priorityGaps = dimensions.filter((d) => d.status === "lacuna_aberta").length;

  const selectedEvidence = evidences.find((e) => e.id === selectedEvidenceId) || evidences[0];

  const filteredEvidences = evidences.filter((e) => {
    const matchCategory = filterCategory === "todas" || e.category === filterCategory;
    const matchStatus = filterStatus === "todas" || e.usageStatus === filterStatus;
    return matchCategory && matchStatus;
  });

  const handleUpdateEvidenceStatus = (id: string, newStatus: "pronta_para_uso" | "precisa_validacao" | "nao_publicar") => {
    setEvidences((prev) =>
      prev.map((item) => (item.id === id ? { ...item, usageStatus: newStatus } : item))
    );
  };

  return (
    <Panel className="space-y-6">
      {/* Cabeçalho do Painel de Confiança */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[var(--mz-card-border)]">
        <div>
          <Eyebrow>Marco Zero · Mês 06</Eyebrow>
          <h3 className="text-xl font-bold text-[var(--mz-text)] mt-1 flex items-center gap-2">
            Painel de Confiança & Sistema de Evidências
            <Badge tone="gold">CDC & CONAR Compliant</Badge>
          </h3>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            Construção de acervo comprobatório legítimo, redução de incertezas e sustentação factual para <strong className="text-[var(--mz-text)]">{brandName}</strong>.
          </p>
        </div>

        {/* Seletor de Áreas do Painel */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] overflow-x-auto">
          <button
            type="button"
            onClick={() => setActiveArea("diagnostico")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "diagnostico"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <HelpCircle className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            1. Diagnóstico & Dúvidas
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("biblioteca")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "biblioteca"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            2. Biblioteca de Provas
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("ativos")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "ativos"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            3. Ativos & Transparência
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("validacao")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "validacao"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Scale className="w-3.5 h-3.5" />
            4. Rotina Ética & Mês 7
          </button>
        </div>
      </div>

      {/* QUADRO DE EVOLUÇÃO OPERACIONAL (Conforme Seção 3 do Playbook Anual) */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)]">
        <div className="space-y-0.5">
          <span className="text-[10px] uppercase font-bold text-[var(--mz-muted)] block">
            Evidências Catalogadas:
          </span>
          <span className="text-2xl font-bold text-[var(--mz-text)]">
            {totalEvidences < 10 ? `0${totalEvidences}` : totalEvidences}
          </span>
          <span className="text-[11px] text-[var(--mz-muted)] block">Total no acervo</span>
        </div>
        <div className="space-y-0.5">
          <span className="text-[10px] uppercase font-bold text-[var(--mz-gold-text)] block">
            Validadas para Uso:
          </span>
          <span className="text-2xl font-bold text-[var(--mz-gold-text)]">
            {validatedEvidences < 10 ? `0${validatedEvidences}` : validatedEvidences}
          </span>
          <span className="text-[11px] text-[var(--mz-muted)] block">Com autorização formal</span>
        </div>
        <div className="space-y-0.5">
          <span className="text-[10px] uppercase font-bold text-[var(--mz-navy)] block">
            Requerem Validação:
          </span>
          <span className="text-2xl font-bold text-[var(--mz-text)]">
            {inValidationEvidences < 10 ? `0${inValidationEvidences}` : inValidationEvidences}
          </span>
          <span className="text-[11px] text-[var(--mz-muted)] block">Documento/termo pendente</span>
        </div>
        <div className="space-y-0.5">
          <span className="text-[10px] uppercase font-bold text-[var(--mz-muted)] block">
            Lacunas Prioritárias:
          </span>
          <span className="text-2xl font-bold text-[var(--mz-text)]">
            {priorityGaps < 10 ? `0${priorityGaps}` : priorityGaps}
          </span>
          <span className="text-[11px] text-[var(--mz-muted)] block">Exigem novas evidências</span>
        </div>
      </div>

      {/* ÁREA 1: DIAGNÓSTICO DE CONFIANÇA & MATRIZ DE DÚVIDAS */}
      {activeArea === "diagnostico" && (
        <div className="space-y-4">
          <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="text-xs font-semibold text-[var(--mz-text)]">
                Ponto de Decisão Prioritário: <strong className="text-[var(--mz-gold-text)]">{priorityDecisionPoint}</strong>
              </span>
            </div>
            <span className="text-[11px] text-[var(--mz-muted)]">
              Momento crítico em que o comprador prudente exige comprovação
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {dimensions.map((dim) => (
              <div
                key={dim.id}
                className="p-4 rounded-xl bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-2.5 flex flex-col justify-between"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                      {dim.dimensionLabel}
                    </span>
                    <Badge tone={DIMENSION_STATUS_BADGES[dim.status].tone}>
                      {DIMENSION_STATUS_BADGES[dim.status].label}
                    </Badge>
                  </div>

                  <h4 className="text-xs font-bold text-[var(--mz-text)] leading-snug">
                    &ldquo;{dim.buyerQuestion}&rdquo;
                  </h4>

                  <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                    <strong className="text-[var(--mz-text)]">Hesitação real:</strong> {dim.businessDoubt}
                  </p>
                </div>

                <div className="pt-2 border-t border-[var(--mz-card-border)] text-[10px] text-[var(--mz-gold-text)] font-medium">
                  <strong>Prova Recomendada:</strong> {dim.recommendedProof}
                </div>
              </div>
            ))}
          </div>

          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] flex items-start gap-2.5 text-xs text-[var(--mz-muted)]">
            <Info className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <p>
              <strong className="text-[var(--mz-text)]">Diretriz do Messy Middle (Google):</strong> Durante a fase de avaliação, o comprador não busca apenas promessas. Ele busca sinais factuais que reduzam o risco percebido da escolha. Identificar qual das 6 dimensões está aberta evita criar materiais que não respondem à dúvida real.
            </p>
          </div>
        </div>
      )}

      {/* ÁREA 2: BIBLIOTECA DE EVIDÊNCIAS & ACERVO */}
      {activeArea === "biblioteca" && (
        <div className="space-y-4">
          {/* Barra de Filtros */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)]">
            <div className="flex items-center gap-2">
              <Filter className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span className="text-xs font-bold text-[var(--mz-text)]">
                Filtrar Acervo de Evidências:
              </span>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {(["todas", "resultado", "capacidade", "processo", "terceiros", "seguranca"] as const).map(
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
                    {cat === "todas" ? "Todas Categorias" : cat}
                  </button>
                )
              )}
            </div>
          </div>

          {/* Grid de Evidências e Painel de Inspeção */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
            {/* Lista de Evidências (7 Colunas) */}
            <div className="lg:col-span-7 space-y-2.5">
              {filteredEvidences.map((ev) => {
                const isSelected = ev.id === selectedEvidenceId;
                return (
                  <div
                    key={ev.id}
                    onClick={() => setSelectedEvidenceId(ev.id)}
                    className={`p-3.5 rounded-xl border transition-all cursor-pointer space-y-2 ${
                      isSelected
                        ? "bg-[var(--mz-gold-subtle)] border-[var(--mz-gold-border)] shadow-xs"
                        : "bg-[var(--mz-card-bg)] border-[var(--mz-card-border)] hover:border-[var(--mz-gold-border)]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                        {ev.categoryLabel}
                      </span>
                      <Badge tone={USAGE_STATUS_BADGES[ev.usageStatus].tone}>
                        {USAGE_STATUS_BADGES[ev.usageStatus].label}
                      </Badge>
                    </div>

                    <h4 className="text-xs font-bold text-[var(--mz-text)]">{ev.title}</h4>

                    <p className="text-[11px] text-[var(--mz-muted)] line-clamp-2">
                      {ev.whatItShows}
                    </p>

                    <div className="flex items-center justify-between pt-1 text-[10px] text-[var(--mz-muted)]">
                      <span>Origem: {ev.productionDate}</span>
                      <span className="text-[var(--mz-text)] font-medium">
                        Autorização: {ev.authorizationStatus === "autorizado_escrito" ? "Formal por escrito" : ev.authorizationStatus === "anonimizado" ? "Anonimizada" : "Pendente"}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Ficha Técnica Detalhada da Evidência Selecionada (5 Colunas) */}
            <div className="lg:col-span-5 p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-3.5">
              <div className="flex items-center justify-between border-b border-[var(--mz-card-border)] pb-2.5">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase tracking-wider">
                  Ficha de Conformidade CDC / CONAR
                </span>
                <Badge tone={USAGE_STATUS_BADGES[selectedEvidence.usageStatus].tone}>
                  {USAGE_STATUS_BADGES[selectedEvidence.usageStatus].label}
                </Badge>
              </div>

              <div>
                <h4 className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                  {selectedEvidence.title}
                </h4>
                <span className="text-[11px] text-[var(--mz-gold-text)] block mt-0.5">
                  {selectedEvidence.categoryLabel} · Produzida em {selectedEvidence.productionDate}
                </span>
              </div>

              <div className="space-y-2 text-xs">
                <div>
                  <strong className="text-[var(--mz-text)] block mb-0.5">O que demonstra:</strong>
                  <p className="text-[var(--mz-muted)] text-[11px] bg-[var(--mz-card-bg)] p-2 rounded-lg border border-[var(--mz-card-border)]">
                    {selectedEvidence.whatItShows}
                  </p>
                </div>

                <div>
                  <strong className="text-[var(--mz-text)] block mb-0.5">Afirmação que sustenta:</strong>
                  <p className="text-[var(--mz-muted)] text-[11px] bg-[var(--mz-card-bg)] p-2 rounded-lg border border-[var(--mz-card-border)]">
                    &ldquo;{selectedEvidence.supportedClaim}&rdquo;
                  </p>
                </div>

                <div>
                  <strong className="text-[var(--mz-text)] block mb-0.5">Origem factual & Contexto:</strong>
                  <p className="text-[var(--mz-muted)] text-[11px] bg-[var(--mz-card-bg)] p-2 rounded-lg border border-[var(--mz-card-border)]">
                    {selectedEvidence.originFactual}. {selectedEvidence.requiredContext}
                  </p>
                </div>
              </div>

              {/* Seletor de Status de Uso da Evidência */}
              <div className="pt-2 border-t border-[var(--mz-card-border)]">
                <span className="text-[10px] font-bold text-[var(--mz-text)] block mb-1.5 uppercase">
                  Classificação de Uso Comercial:
                </span>
                <div className="flex flex-wrap gap-1">
                  {(["pronta_para_uso", "precisa_validacao", "nao_publicar"] as const).map(
                    (st) => (
                      <button
                        key={st}
                        type="button"
                        onClick={() => handleUpdateEvidenceStatus(selectedEvidence.id, st)}
                        className={`px-2 py-1 text-[10px] rounded-md font-bold transition-all cursor-pointer ${
                          selectedEvidence.usageStatus === st
                            ? "bg-[var(--mz-gold)] text-black shadow-xs"
                            : "bg-[var(--mz-card-bg)] text-[var(--mz-muted)] border border-[var(--mz-card-border)] hover:text-[var(--mz-text)]"
                        }`}
                      >
                        {USAGE_STATUS_BADGES[st].label}
                      </button>
                    )
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ÁREA 3: ATIVOS DE CONFIANÇA & TRANSPARÊNCIA */}
      {activeArea === "ativos" && (
        <div className="space-y-5">
          {/* Card do Estudo de Caso Estruturado em 5 Etapas */}
          <div className="p-4 sm:p-5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-3.5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Estudo de Caso Estruturado em 5 Partes (Sem Exageros Publicitários)
                </h4>
              </div>
              <Badge tone="gold">Factual & Autorizado</Badge>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-5 gap-2.5 text-xs">
              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  1. Contexto
                </span>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Profissional com perda frequente de contatos por falta de resposta rápida nos horários de pico.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  2. Desafio
                </span>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Organizar o primeiro contato sem exigir preenchimento de formulários longos e cansativos.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  3. Intervenção
                </span>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Instalação de Link Page direta para WhatsApp com 1 pergunta de triagem e acolhimento em 3 min.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  4. Resultado
                </span>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Tempo de resposta caiu de 4h para 12 min; 8 novos clientes qualificados fechados em 30 dias.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  5. Limitações
                </span>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Exigiu disciplina diária da recepção; resultados dependem do alinhamento operacional.
                </p>
              </div>
            </div>
          </div>

          {/* Central de Transparência: FAQ + "Para quem é / Para quem não é" */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Bloco de FAQ Comercial */}
            <div className="p-4 rounded-xl bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-3">
              <div className="flex items-center gap-2">
                <HelpCircle className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold text-[var(--mz-text)] uppercase tracking-wider">
                  FAQ Comercial Objetivo
                </h5>
              </div>

              <div className="space-y-2 text-xs">
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] space-y-1">
                  <strong className="text-[var(--mz-text)] block">O que está incluso na entrega?</strong>
                  <p className="text-[var(--mz-muted)] text-[11px]">
                    Estruturação completa da presença, alinhamento da oferta e instalação do roteiro de atendimento com garantia legal.
                  </p>
                </div>
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] space-y-1">
                  <strong className="text-[var(--mz-text)] block">Quais são os prazos de execução?</strong>
                  <p className="text-[var(--mz-muted)] text-[11px]">
                    O primeiro ciclo é ativado em até 7 dias úteis após a entrega das informações essenciais pelo cliente.
                  </p>
                </div>
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] space-y-1">
                  <strong className="text-[var(--mz-text)] block">O que acontece se eu precisar de suporte?</strong>
                  <p className="text-[var(--mz-muted)] text-[11px]">
                    Acompanhamento direto por canal dedicado com prazo médio de retorno em menos de 2 horas úteis.
                  </p>
                </div>
              </div>
            </div>

            {/* Bloco de Delimitação de Escopo */}
            <div className="p-4 rounded-xl bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-3">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold text-[var(--mz-text)] uppercase tracking-wider">
                  Delimitação Ética de Escopo
                </h5>
              </div>

              <div className="space-y-2.5 text-xs">
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] space-y-1">
                  <strong className="text-[var(--mz-gold-text)] block">Para quem É indicada:</strong>
                  <p className="text-[var(--mz-text)] text-[11px] leading-relaxed">
                    Empreendedores, profissionais liberais e pequenas empresas que prestam serviços de valor e buscam previsibilidade comercial através de processos sóbrios e consistentes.
                  </p>
                </div>

                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-muted)] space-y-1">
                  <strong className="text-[var(--mz-muted)] block">Para quem NÃO é indicada:</strong>
                  <p className="text-[var(--mz-muted)] text-[11px] leading-relaxed">
                    Quem busca atalhos milagrosos, promessas irreais de faturamento sem trabalho, ou quem não tem capacidade de responder com pontualidade aos clientes interessados.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Comparativo Visual do Ponto de Contato Comercial */}
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <GitBranch className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold text-[var(--mz-text)]">
                  Registro de Versões do Ponto de Contato (Semana 23)
                </h5>
              </div>
              <Badge tone="steel">Histórico de Ativação</Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1.5">
                <span className="text-[10px] font-bold text-[var(--mz-muted)] uppercase">
                  Versão 1.0 (Anterior)
                </span>
                <p className="text-[var(--mz-muted)] text-[11px] leading-relaxed">
                  Página apenas com descrição genérica da oferta e botão de WhatsApp sem nenhuma comprovação de capacidade ou transparência de processo.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-gold-border)] space-y-1.5">
                <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                  Versão 2.0 (Atual com Provas)
                </span>
                <p className="text-[var(--mz-text)] text-[11px] leading-relaxed">
                  Inclusão do Estudo de Caso contextualizado, bloco &ldquo;Para quem é / Para quem não é&rdquo; e 2 avaliações autênticas logo antes do botão de contato.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ÁREA 4: ROTINA ÉTICA DE FEEDBACK & TRANSIÇÃO PARA MÊS 7 */}
      {activeArea === "validacao" && (
        <div className="space-y-4">
          {/* Procedimento de Coleta Ética de Feedback */}
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <UserCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Procedimento Ético de Coleta de Feedback (CDC & CONAR)
                </h4>
              </div>
              <Badge tone="gold">Sem Incentivos Comprados</Badge>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs pt-1">
              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <strong className="text-[var(--mz-text)] block">1. Momento Adequado:</strong>
                <p className="text-[var(--mz-muted)] text-[11px]">
                  Solicitar a opinião entre 7 e 10 dias após a conclusão ou primeiro resultado percebido, quando a experiência está consolidada.
                </p>
              </div>
              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <strong className="text-[var(--mz-text)] block">2. Perguntas Neutras:</strong>
                <p className="text-[var(--mz-muted)] text-[11px]">
                  Fazer perguntas abertas que acolham elogios, sugestões e críticas francas (sem induzir respostas positivas forçadas).
                </p>
              </div>
              <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
                <strong className="text-[var(--mz-text)] block">3. Consentimento Formal:</strong>
                <p className="text-[var(--mz-muted)] text-[11px]">
                  Termo explícito assinado ou confirmado por escrito antes de qualquer veiculação comercial de nome, imagem ou voz.
                </p>
              </div>
            </div>
          </div>

          {/* Diretrizes Regulatórias de Sobriedade */}
          <div className="p-4 rounded-xl bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-2 text-xs">
            <h5 className="font-bold text-[var(--mz-text)] uppercase tracking-wider text-[11px] flex items-center gap-2">
              <Scale className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              Diretrizes de Sobriedade Legal & Regulamentar
            </h5>
            <ul className="space-y-1.5 text-[11px] text-[var(--mz-muted)] list-disc pl-4">
              <li>
                <strong className="text-[var(--mz-text)]">Código de Defesa do Consumidor (CDC):</strong> Toda informação publicitária obriga o fornecedor e deve ser factualmente demonstrável. Proibida publicidade enganosa, inclusive por omissão de limites.
              </li>
              <li>
                <strong className="text-[var(--mz-text)]">Código Brasileiro de Autorregulamentação Publicitária (CONAR):</strong> Testemunhais devem ser genuínos, documentados e jamais podem induzir o consumidor a esperar resultados idênticos ou típicos.
              </li>
              <li>
                <strong className="text-[var(--mz-text)]">Políticas Oficiais do Google:</strong> Veda terminantemente oferecer descontos, compensações financeiras ou brindes em troca de avaliações, além de proibir a seleção unilateral de avaliações positivas.
              </li>
            </ul>
          </div>

          {/* Pacote de Transição para o Mês 7 (Captação & Acompanhamento de Oportunidades) */}
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <ArrowRight className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h4 className="text-sm font-bold text-[var(--mz-text)]">
                  Passagem de Bastão para o Mês 07: Captação & Acompanhamento
                </h4>
              </div>
              <Badge tone="gold">Insumos para o Pipeline</Badge>
            </div>

            <p className="text-xs text-[var(--mz-text)] leading-relaxed">
              O Mês 6 entrega ao próximo ciclo um arsenal de respostas sólidas e comprovadas. O vendedor de <strong className="text-[var(--mz-gold-text)]">{brandName}</strong> não precisará improvisar explicações diante de hesitações comuns. O Mês 7 organizará o registro desses contatos em um pipeline simples, com rotina de acompanhamento consultivo e motivos de perda mapeados.
            </p>

            <div className="pt-2 border-t border-[var(--mz-card-border)] flex items-start gap-2 text-[11px] text-[var(--mz-muted)]">
              <Info className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
              <span>
                <strong>Pergunta Orientadora do Mês 7:</strong> &ldquo;Agora que a oferta possui evidências sólidas que reduzem a incerteza do comprador, como organizar o atendimento e o acompanhamento das oportunidades para que nenhuma conversa qualificada se perca?&rdquo;
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Nota Metodológica de Sobriedade */}
      <div className="flex items-start gap-2.5 p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs text-[var(--mz-muted)]">
        <Info className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-[var(--mz-text)] font-semibold">Diretriz de Confiança do Vrtice:</strong> Confiança não é uma nota subjetiva nem uma maquiagem estética. É a consistência entre o que a empresa afirma e o que consegue comprovar com fatos, processos claros e respeito ao comprador.
        </p>
      </div>
    </Panel>
  );
}
