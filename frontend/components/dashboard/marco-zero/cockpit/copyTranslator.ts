import type {
  BrandHealthHeadlineSummary,
  BrandHealthSummaryPayload,
  CockpitAlert,
  ExecutiveAlertViewModel,
  ExecutiveMoveViewModel,
  OverviewCockpitPayload,
} from "./types";

export const TARGET_AREA_ROUTE: Record<string, string> = {
  marca: "/dashboard/meu-negocio",
  mercado: "/dashboard/meu-negocio",
  estrategia: "/dashboard/meu-negocio",
  execucao: "/dashboard/conteudo",
  resultados: "/dashboard/resultados",
  conta: "/dashboard/configuracoes",
};

const STAGE_LABEL_MAP: Record<string, { label: string; tone: "gold" | "steel" | "muted" }> = {
  operating: { label: "Operação Ativa", tone: "gold" },
  preliminary: { label: "Base Estratégica em Construção", tone: "steel" },
  first_access: { label: "Primeiro Ciclo", tone: "muted" },
};

export function translateMaturityStage(stage?: string): {
  label: string;
  tone: "gold" | "steel" | "muted";
} {
  return STAGE_LABEL_MAP[stage || ""] || { label: "Ciclo Inicial", tone: "muted" };
}

export function cleanTechnicalCopy(raw: string): string {
  return raw
    .replace(/\bBrand Memory\b/gi, "Identidade da Marca")
    .replace(/\b02\.\s*Minha Marca\b/gi, "Dados do Negócio")
    .replace(/\b03\.\s*Mercado\b/gi, "Mercado")
    .replace(/\b04\.\s*Estratégia\b/gi, "Estratégia")
    .replace(/\b05\.\s*Execução\b/gi, "Estúdio")
    .replace(/\bDados insuficientes\b/gi, "leitura parcial do canal");
}

function cleanEvidenceRef(raw?: string): string | null {
  if (!raw || !raw.trim()) return null;
  const cleaned = cleanTechnicalCopy(raw.trim());
  if (/^(0 decisões|Faltam:)/i.test(cleaned)) return null;
  return cleaned;
}

export interface CockpitFallbackState {
  hasBriefing: boolean;
  hasStrategy: boolean;
  pendingTasksCount: number;
  activeDecisionsCount: number;
}

export function buildExecutiveMove(
  cockpit: OverviewCockpitPayload | null,
  fallback: CockpitFallbackState
): ExecutiveMoveViewModel {
  if (!cockpit) {
    if (!fallback.hasBriefing) {
      return {
        code: "COMPLETE_FIRST_ACCESS",
        eyebrow: "Ponto de Partida",
        headline: "Definir a tese inicial da marca",
        rationale:
          "Registre público, proposta de valor e objetivo de 90 dias para destravar estudos e pautas autorais.",
        evidenceChip: null,
        ctaLabel: "Completar Dados do Negócio",
        href: "/dashboard/meu-negocio?modal=estudo",
        opensQuickDecision: false,
      };
    }
    if (fallback.activeDecisionsCount === 0) {
      return {
        code: "REGISTER_FIRST_DECISION",
        eyebrow: "Prioridade do Ciclo",
        headline: "Cravar a 1ª decisão estratégica deste ciclo",
        rationale:
          "Conectar posicionamento, evidência de mercado e meta comercial orienta tudo o que vai para o ar.",
        evidenceChip: null,
        ctaLabel: "Registrar Decisão Agora",
        href: "#decisoes-ativas",
        opensQuickDecision: true,
      };
    }
    return {
      code: "CREATE_LINKED_PIECE",
      eyebrow: "Próxima Jogada",
      headline: "Transformar a direção da semana em peça com o Olavo",
      rationale:
        fallback.pendingTasksCount > 0
          ? `Há ${fallback.pendingTasksCount} pauta(s) na fila pronta(s) para ganhar estrutura 50/50 com sua voz.`
          : "Leve o foco ativo da marca para o Estúdio e gere o próximo roteiro ou legenda autoral.",
      evidenceChip: null,
      ctaLabel: "Escrever no Estúdio",
      href: "/dashboard/conteudo",
      opensQuickDecision: false,
    };
  }

  const nba = cockpit.next_best_action;
  const route = TARGET_AREA_ROUTE[nba.target_area] || "/dashboard/meu-negocio";
  const evidenceChip = cleanEvidenceRef(nba.evidence_ref);

  switch (nba.code) {
    case "COMPLETE_FIRST_ACCESS":
      return {
        code: nba.code,
        eyebrow: "Ponto de Partida",
        headline: "Definir a tese inicial da marca",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Completar Dados da Marca",
        href: "/dashboard/meu-negocio?modal=estudo",
        opensQuickDecision: false,
      };
    case "REVIEW_INFERRED_MEMORY":
      return {
        code: nba.code,
        eyebrow: "Curadoria de Identidade",
        headline: "Validar descobertas de mercado antes de virar regra da marca",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Revisar Identidade",
        href: "/dashboard/meu-negocio",
        opensQuickDecision: false,
      };
    case "RESOLVE_PENDING_APPROVALS":
      return {
        code: nba.code,
        eyebrow: "Pronto para Publicar",
        headline: "Liberar peças prontas aguardando sua aprovação",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Abrir Aprovações no Estúdio",
        href: "/dashboard/conteudo",
        opensQuickDecision: false,
      };
    case "CONVERT_TOP_OPPORTUNITY": {
      const oppTitle = nba.title.replace(/^Avaliar oportunidade:\s*/i, "").trim();
      return {
        code: nba.code,
        eyebrow: "Sinal Quente de Mercado",
        headline: oppTitle || "Converter oportunidade mapeada em decisão estratégica",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Configurar em Meu Negócio",
        href: "/dashboard/meu-negocio",
        opensQuickDecision: false,
      };
    }
    case "REGISTER_FIRST_DECISION":
      return {
        code: nba.code,
        eyebrow: "Prioridade do Ciclo",
        headline: "Cravar a 1ª decisão estratégica deste ciclo",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip: null,
        ctaLabel: "Registrar Decisão Agora",
        href: "#decisoes-ativas",
        opensQuickDecision: true,
      };
    case "CREATE_LINKED_PIECE":
      return {
        code: nba.code,
        eyebrow: "Ritmo Editorial",
        headline: "Transformar a decisão ativa em peça no Estúdio com o Olavo",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Escrever com Olavo",
        href: "/dashboard/conteudo",
        opensQuickDecision: false,
      };
    case "REVIEW_BRAND_RESULTS":
    default:
      return {
        code: nba.code,
        eyebrow: "Leitura de Ciclo",
        headline: "Medir coerência da marca e retorno comercial recente",
        rationale: cleanTechnicalCopy(nba.why_it_matters),
        evidenceChip,
        ctaLabel: "Abrir Resultados",
        href: route,
        opensQuickDecision: false,
      };
  }
}

export function summarizeBrandHealth(
  health: BrandHealthSummaryPayload | null
): BrandHealthHeadlineSummary {
  if (!health || !Array.isArray(health.category_a_health) || health.category_a_health.length === 0) {
    return {
      evaluatedCount: 0,
      totalCount: 5,
      headline: "Em consolidação",
      sublabel: "A leitura evolui com posicionamento, estudo e peças publicadas.",
      tone: "muted",
    };
  }

  const dims = health.category_a_health;
  const evaluated = dims.filter((d) => d.status === "evaluated");
  const nextUnlock = dims.find((d) => d.status !== "evaluated")?.missing_to_unlock;

  if (evaluated.length >= 3) {
    return {
      evaluatedCount: evaluated.length,
      totalCount: dims.length,
      headline: `${evaluated.length}/${dims.length} consistentes`,
      sublabel: nextUnlock ? cleanTechnicalCopy(nextUnlock) : "Pilares sustentados por evidência e aprovação.",
      tone: "gold",
    };
  }

  return {
    evaluatedCount: evaluated.length,
    totalCount: dims.length,
    headline: `${evaluated.length}/${dims.length} mapeados`,
    sublabel: nextUnlock
      ? cleanTechnicalCopy(nextUnlock)
      : "Complete briefing e 1 decisão para consolidar a saúde da marca.",
    tone: "muted",
  };
}

const ALERT_LABEL_BY_AREA: Record<string, string> = {
  marca: "Ajustar",
  execucao: "Abrir Estúdio",
  conta: "Conectar",
  mercado: "Ver Mercado",
  resultados: "Ver Resultados",
};

export function translateAlerts(alerts: CockpitAlert[] | undefined): ExecutiveAlertViewModel[] {
  if (!Array.isArray(alerts) || alerts.length === 0) return [];
  return alerts.slice(0, 2).map((alert) => ({
    code: alert.code,
    severity: alert.severity === "warning" ? "warning" : "info",
    message: cleanTechnicalCopy(alert.message),
    href: TARGET_AREA_ROUTE[alert.target_area] || "/dashboard/meu-negocio",
    actionLabel: ALERT_LABEL_BY_AREA[alert.target_area] || "Abrir",
  }));
}
