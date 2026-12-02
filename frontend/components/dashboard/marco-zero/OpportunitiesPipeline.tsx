"use client";

import React, { useState } from "react";
import {
  Users,
  Kanban,
  MessageSquare,
  TrendingDown,
  ShieldCheck,
  CheckCircle2,
  Clock,
  ArrowRight,
  Plus,
  Search,
  Filter,
  Copy,
  Check,
  AlertCircle,
  HelpCircle,
  Phone,
  Send,
  Calendar,
  X,
  ChevronRight,
  ExternalLink,
  Lock,
  FileText,
  AlertTriangle,
  RotateCcw,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

export type PipelineStageId =
  | "novo"
  | "atendimento"
  | "qualificado"
  | "proposta"
  | "ganho"
  | "perdido";

export interface PipelineStageConfig {
  id: PipelineStageId;
  name: string;
  order: number;
  entryCriteria: string;
  exitCriteria: string;
  badgeTone: "gold" | "steel" | "muted" | "rose";
}

export interface CommercialOpportunity {
  id: string;
  contactName: string;
  companyOrNiche?: string;
  channel: "whatsapp" | "instagram" | "linkpage" | "indicacao" | "outro";
  channelLabel: string;
  stage: PipelineStageId;
  initialNeed: string;
  nextAction: string;
  nextActionDate: string; // "Hoje", "Amanhã", ou data YYYY-MM-DD
  daysInStage: number;
  valueEstimate?: string;
  hasOverdueAction?: boolean;
  hasMissingAction?: boolean;
  lossReasonCategory?: string;
  lossObservation?: string;
  createdAt: string;
}

export interface CommercialScript {
  id: string;
  title: string;
  situation: string;
  objective: string;
  channelSuggested: string;
  templateText: string;
  tags: string[];
}

export interface LossReasonData {
  id: string;
  category: string;
  description: string;
  count: number;
  percentage: number;
  feedToMonth8Lesson: string;
}

interface OpportunitiesPipelineProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

const PIPELINE_STAGES: PipelineStageConfig[] = [
  {
    id: "novo",
    name: "1. Novo Contato",
    order: 1,
    entryCriteria: "Chegada de mensagem, preenchimento de formulário ou indicação direta.",
    exitCriteria: "Acolhido com mensagem inicial e canal de conversa estabelecido.",
    badgeTone: "steel",
  },
  {
    id: "atendimento",
    name: "2. Em Atendimento",
    order: 2,
    entryCriteria: "Conversa iniciada e primeiras mensagens trocadas.",
    exitCriteria: "Informações essenciais de necessidade, momento e porte obtidas.",
    badgeTone: "steel",
  },
  {
    id: "qualificado",
    name: "3. Qualificado",
    order: 3,
    entryCriteria: "Necessidade, momento e perfil atendem aos critérios da oferta.",
    exitCriteria: "Cliente aceita receber a proposta detalhada ou agendar alinhamento.",
    badgeTone: "gold",
  },
  {
    id: "proposta",
    name: "4. Proposta / Decisão",
    order: 4,
    entryCriteria: "Proposta de escopo, prazos e condições financeiras enviada.",
    exitCriteria: "Decisão tomada pelo cliente: contratação confirmada ou encerramento.",
    badgeTone: "gold",
  },
  {
    id: "ganho",
    name: "5. Ganho (Contratado)",
    order: 5,
    entryCriteria: "Aceite formal da proposta e início dos trâmites de onboarding.",
    exitCriteria: "Transição concluída para a operação e início da execução do serviço.",
    badgeTone: "gold",
  },
  {
    id: "perdido",
    name: "6. Perdido / Sem Avanço",
    order: 6,
    entryCriteria: "Recusa expressa, desistência ou esgotamento da régua de follow-up.",
    exitCriteria: "Registro obrigatório do motivo factual de perda arquivado.",
    badgeTone: "rose",
  },
];

const DEFAULT_OPPORTUNITIES: CommercialOpportunity[] = [
  {
    id: "opp-1",
    contactName: "Dra. Mariana Vasconcelos",
    companyOrNiche: "Clínica Odontológica",
    channel: "whatsapp",
    channelLabel: "WhatsApp Direto",
    stage: "novo",
    initialNeed: "Quer estruturar o posicionamento e organizar a atração de pacientes particulares.",
    nextAction: "Enviar mensagem de acolhimento rápido e perguntas de triagem inicial.",
    nextActionDate: "Hoje",
    daysInStage: 1,
    valueEstimate: "R$ 2.400",
    hasOverdueAction: false,
    hasMissingAction: false,
    createdAt: "2026-11-01",
  },
  {
    id: "opp-2",
    contactName: "Lucas Mendes",
    companyOrNiche: "Consultoria de Finanças Pessoais",
    channel: "instagram",
    channelLabel: "Direct Instagram",
    stage: "atendimento",
    initialNeed: "Interessado em alinhar mensagem de vendas na Link Page e validar oferta de mentoria.",
    nextAction: "Confirmar momento de compra e escopo desejado via roteiro de triagem.",
    nextActionDate: "Hoje",
    daysInStage: 2,
    valueEstimate: "R$ 1.800",
    hasOverdueAction: false,
    hasMissingAction: false,
    createdAt: "2026-10-31",
  },
  {
    id: "opp-3",
    contactName: "Carla Silveira",
    companyOrNiche: "Estúdio de Arquitetura",
    channel: "linkpage",
    channelLabel: "Formulário Link Page",
    stage: "qualificado",
    initialNeed: "Busca reposicionamento de marca após 5 anos no mercado para atrair projetos comerciais.",
    nextAction: "Apresentar modelo de proposta com escopo fechado e prazos definidos.",
    nextActionDate: "Amanhã",
    daysInStage: 3,
    valueEstimate: "R$ 3.500",
    hasOverdueAction: false,
    hasMissingAction: false,
    createdAt: "2026-10-29",
  },
  {
    id: "opp-4",
    contactName: "Eduardo Antunes",
    companyOrNiche: "Escritório de Contabilidade Digital",
    channel: "indicacao",
    channelLabel: "Indicação de Cliente",
    stage: "proposta",
    initialNeed: "Estruturação de funil editorial e rotina de atendimento comercial para B2B.",
    nextAction: "Executar Follow-up 1 (48h pós-proposta) para esclarecer dúvidas de cronograma.",
    nextActionDate: "Hoje",
    daysInStage: 2,
    valueEstimate: "R$ 4.200",
    hasOverdueAction: false,
    hasMissingAction: false,
    createdAt: "2026-10-27",
  },
  {
    id: "opp-5",
    contactName: "Renata Prado",
    companyOrNiche: "Nutrição Clínica & Esportiva",
    channel: "whatsapp",
    channelLabel: "WhatsApp Direto",
    stage: "proposta",
    initialNeed: "Pacote de posicionamento e lançamento do programa de acompanhamento semestral.",
    nextAction: "",
    nextActionDate: "Pendente",
    daysInStage: 5,
    valueEstimate: "R$ 2.200",
    hasOverdueAction: true,
    hasMissingAction: true,
    createdAt: "2026-10-24",
  },
  {
    id: "opp-6",
    contactName: "Guilherme Siqueira",
    companyOrNiche: "Agência de Desenvolvimento Web",
    channel: "linkpage",
    channelLabel: "Formulário Link Page",
    stage: "ganho",
    initialNeed: "Revisão estratégica da proposta comercial e implantação do pipeline de vendas.",
    nextAction: "Enviar formulário de onboarding e agendar sessão de alinhamento.",
    nextActionDate: "Concluído",
    daysInStage: 7,
    valueEstimate: "R$ 3.800",
    hasOverdueAction: false,
    hasMissingAction: false,
    createdAt: "2026-10-20",
  },
  {
    id: "opp-7",
    contactName: "Fernanda Toledo",
    companyOrNiche: "E-commerce de Cosméticos Naturais",
    channel: "instagram",
    channelLabel: "Direct Instagram",
    stage: "perdido",
    initialNeed: "Campanhas de tráfego pago imediatas e gestão diária de redes sociais.",
    nextAction: "Arquivado",
    nextActionDate: "-",
    daysInStage: 4,
    valueEstimate: "R$ 2.000",
    hasOverdueAction: false,
    hasMissingAction: false,
    lossReasonCategory: "Sem adequação ao escopo da oferta",
    lossObservation: "Cliente buscava agência operacional de tráfego e postagens diárias, fora do escopo de consultoria estratégica do Vrtice.",
    createdAt: "2026-10-22",
  },
];

const COMMERCIAL_SCRIPTS: CommercialScript[] = [
  {
    id: "script-1",
    title: "1. Acolhimento Inicial Rápido",
    situation: "Cliente acaba de enviar a primeira mensagem no WhatsApp ou Direct.",
    objective: "Responder rapidamente, validar que é uma pessoa real e situar o canal com cordialidade sem empurrar vendas.",
    channelSuggested: "WhatsApp / Direct",
    templateText: `Olá, {nome}! Obrigado pelo contato. Recebi sua mensagem por aqui.

Vi que você tem interesse em {oferta}. Para eu te orientar da melhor forma: o que motivou sua busca neste momento e qual é o principal objetivo que você quer atingir nas próximas semanas?`,
    tags: ["Acolhimento", "Primeiro Contato"],
  },
  {
    id: "script-2",
    title: "2. Triagem & Diagnóstico Mínimo",
    situation: "Após a primeira resposta do cliente, para entender momento e necessidade sem fazer um interrogatório.",
    objective: "Levantar os critérios essenciais de qualificação de maneira leve e conversacional.",
    channelSuggested: "WhatsApp",
    templateText: `Perfeito, {nome}, faz todo sentido. 

Para termos certeza de que nossa metodologia realmente atende o que você precisa: você já conta com uma estrutura em andamento ou está estruturando esse posicionamento do zero? 

E qual prazo você tem em mente para ver essa operação rodando?`,
    tags: ["Triagem", "Qualificação"],
  },
  {
    id: "script-3",
    title: "3. Apresentação Clara da Oferta",
    situation: "Oportunidade qualificada; cliente quer entender como funciona o trabalho.",
    objective: "Apresentar a proposta de valor, o que está incluso, o que não está incluso e o método de trabalho.",
    channelSuggested: "WhatsApp / E-mail",
    templateText: `Ótimo, {nome}! Pelo que conversamos, o que você busca se encaixa exatamente no escopo de {oferta}.

Nosso trabalho funciona em etapas práticas e transparentes:
1. Diagnóstico e mapeamento da situação atual;
2. Construção dos ativos prioritários de posicionamento e narrativa;
3. Alinhamento operacional para aplicação no seu dia a dia.

Trabalhamos com entregas semanais acompanhadas, sem jargões desnecessários ou dependência técnica complexa. Posso te enviar o resumo com o cronograma e os valores para você avaliar com calma?`,
    tags: ["Apresentação", "Oferta"],
  },
  {
    id: "script-4",
    title: "4. Envio de Proposta & Preço",
    situation: "Apresentação formal dos valores e das opções de contratação.",
    objective: "Transmitir o preço com firmeza, clareza e contextualização do valor sem rodeios.",
    channelSuggested: "WhatsApp / PDF Resumo",
    templateText: `Olá, {nome}! Conforme combinamos, preparei o resumo da nossa proposta para {oferta}:

• Escopo: {escopo_resumido}
• Prazo de execução: {prazo_semanas}
• Investimento: {valor_total} (com opção em até {condicoes_parcelamento})

A proposta detalhada com todas as garantias e entregas está no arquivo anexo. Você consegue dar uma olhada e me dizer o que achou até {data_proxima}?`,
    tags: ["Proposta", "Preço"],
  },
  {
    id: "script-5",
    title: "5. Resposta a Pedido de Desconto",
    situation: "Cliente pede desconto no valor ou condição que altera a margem.",
    objective: "Manter o posicionamento com elegância, oferecendo alternativas de escopo em vez de desvalorizar a entrega.",
    channelSuggested: "WhatsApp",
    templateText: `Entendo perfeitamente, {nome}. Respeitamos o momento de investimento de cada negócio.

Nossos valores refletem o nível de dedicação direta e o método que aplicamos em cada entrega. Para mantermos esse padrão, não conseguimos reduzir o valor do pacote completo.

O que podemos fazer, caso seja melhor para o seu fluxo de caixa:
1. Ajustar o parcelamento em mais vezes; ou
2. Iniciar por uma etapa essencial e contratar os módulos seguintes conforme os primeiros resultados aparecerem.

Alguma dessas alternativas funciona melhor para você?`,
    tags: ["Negociação", "Preço"],
  },
  {
    id: "script-6",
    title: "6. Resposta para Pedido Fora do Escopo",
    situation: "Cliente solicita um serviço que o negócio não realiza (ex: tráfego pago, posts diários, design avulso).",
    objective: "Negar com clareza ética, explicar a razão e se possível indicar um parceiro de confiança.",
    channelSuggested: "WhatsApp",
    templateText: `Obrigado pela transparência, {nome}!

Para sermos muito responsáveis com seu investimento: nós não realizamos {servico_fora_escopo}. Nosso foco no Vrtice é exclusivamente a estruturação de posicionamento, clareza comercial e sistema editorial sustentável.

Acreditamos que fazer muitas coisas diferentes dilui a qualidade do que entregamos. Se você desejar, posso te recomendar profissionais sérios que são especializados exatamente nisso. Faz sentido para você?`,
    tags: ["Escopo", "Alinhamento Ético"],
  },
  {
    id: "script-7",
    title: "7. Follow-up 1 — 48h após Proposta",
    situation: "Passaram-se 2 dias do envio da proposta e o cliente não se manifestou.",
    objective: "Reabrir o canal com leveza, sem tom de cobrança, focado em sanar dúvidas pontuais.",
    channelSuggested: "WhatsApp",
    templateText: `Olá, {nome}, tudo bem?

Passando apenas para checar se você conseguiu abrir o material que enviei sobre {oferta}.

Ficou alguma dúvida sobre o cronograma, as entregas ou a forma de pagamento que eu possa esclarecer para te ajudar na avaliação?`,
    tags: ["Follow-up", "48h"],
  },
  {
    id: "script-8",
    title: "8. Follow-up 2 — 5 dias após Proposta",
    situation: "Passaram-se 5 dias sem retorno após o primeiro follow-up.",
    objective: "Oferecer um contexto útil relacionado à necessidade dele e dar um toque cordial.",
    channelSuggested: "WhatsApp",
    templateText: `Oi, {nome}! Espero que sua semana esteja produtiva.

Lembrei da questão que você mencionou sobre {dor_ou_objetivo_do_cliente}. Encontrei esse ponto com frequência em projetos parecidos e a chave foi justamente organizar o fluxo antes de acelerar a divulgação.

Se você ainda estiver avaliando o início para este mês, temos disponibilidade para abrir seu cronograma a partir da próxima semana. Como estão suas prioridades por aí?`,
    tags: ["Follow-up", "5 dias"],
  },
  {
    id: "script-9",
    title: "9. Follow-up 3 — Encerramento Elegante",
    situation: "Passaram-se 10 a 14 dias sem resposta conclusiva.",
    objective: "Liberar o cliente de qualquer constrangimento, encerrar o contato no pipeline e deixar a porta aberta.",
    channelSuggested: "WhatsApp",
    templateText: `Olá, {nome}! Tudo bem?

Imagino que sua rotina esteja corrida e que este momento talvez exija foco em outras prioridades. Perfeitamente compreensível.

Vou arquivar a nossa proposta por aqui para não incomodar seu WhatsApp. Se no futuro fizer sentido retomar a estruturação de {oferta}, será um prazer conversar novamente.

Desejo muito sucesso nos seus projetos!`,
    tags: ["Follow-up", "Encerramento"],
  },
  {
    id: "script-10",
    title: "10. Confirmação de Opt-out / Descadastramento",
    situation: "Cliente diz expressamente que não deseja mais receber contatos ou que não tem interesse.",
    objective: "Cumprir imediatamente a LGPD e as políticas do WhatsApp Business, confirmando a exclusão sem insistência.",
    channelSuggested: "WhatsApp",
    templateText: `Entendido perfeitamente, {nome}. Seu contato já foi removido da nossa lista de acompanhamento e você não receberá novas mensagens.

Agradecemos o tempo que você nos dedicou e respeitamos totalmente sua decisão. Se precisar de algo no futuro, você já tem nosso canal. Um abraço!`,
    tags: ["Compliance", "LGPD", "Opt-out"],
  },
];

const LOSS_REASONS_METRICS: LossReasonData[] = [
  {
    id: "loss-1",
    category: "Sem retorno após follow-up completo",
    description: "Cliente não respondeu aos 3 contatos de acompanhamento e o contato foi encerrado elegantemente.",
    count: 7,
    percentage: 35,
    feedToMonth8Lesson: "Indica necessidade de qualificar melhor o momento de compra na triagem inicial (Semana 1) e reduzir tempo da primeira resposta.",
  },
  {
    id: "loss-2",
    category: "Sem adequação ao escopo da oferta",
    description: "Necessidade do cliente exigia serviços operacionais avulsos que a empresa não executa estrategicamente.",
    count: 4,
    percentage: 20,
    feedToMonth8Lesson: "Alimenta diretamente o Mês 08: necessidade de deixar a seção 'Para quem NÃO é' ainda mais explícita na página e nos roteiros.",
  },
  {
    id: "loss-3",
    category: "Preço ou condições de pagamento",
    description: "Cliente considerou o valor acima do orçamento disponível ou solicitou parcelamentos mais longos.",
    count: 3,
    percentage: 15,
    feedToMonth8Lesson: "Insumo central para o Mês 08 (Oferta, Pacote e Preço): testar ancoragem de valor, dividir em módulos ou oferecer entrada facilitada.",
  },
  {
    id: "loss-4",
    category: "Prazo incompatível",
    description: "Cliente tinha urgência inatingível ou projeto planejado apenas para o ano seguinte.",
    count: 2,
    percentage: 10,
    feedToMonth8Lesson: "Avaliar criação de um produto express de diagnóstico rápido ou esteira de pré-agendamento de cronograma.",
  },
  {
    id: "loss-5",
    category: "Pedido de escopo não atendido",
    description: "Cliente desejava acompanhamento estendido ou entregáveis adicionais não inclusos no pacote padrão.",
    count: 2,
    percentage: 10,
    feedToMonth8Lesson: "Sinaliza oportunidade para o Mês 08 de criar 'Add-ons' (adicionais modulares) de escopo com precificação independente.",
  },
  {
    id: "loss-6",
    category: "Escolheu alternativa ou concorrente",
    description: "Optou por contratação interna, agência genérica ou ferramenta automatizada.",
    count: 1,
    percentage: 5,
    feedToMonth8Lesson: "Reforçar no Mês 08 o diferencial do mecanismo único e o contraste contra o modelo tradicional de agência.",
  },
  {
    id: "loss-7",
    category: "Desistência ou adiamento interno",
    description: "Decisão pausada por contingências orçamentárias ou reestruturação interna do cliente.",
    count: 1,
    percentage: 5,
    feedToMonth8Lesson: "Criar lista de reaquecimento trimestral ética para recontato com novo contexto.",
  },
];

export function OpportunitiesPipeline({
  brandName = "Vrtice",
  primaryOffer = "sua oferta principal",
  buyerSituation = "busca de clareza e atendimento comercial ágil",
}: OpportunitiesPipelineProps) {
  const [activeArea, setActiveArea] = useState<"pipeline" | "respostas" | "perdas" | "compliance">("pipeline");
  const [opportunities, setOpportunities] = useState<CommercialOpportunity[]>(DEFAULT_OPPORTUNITIES);
  const [filterStage, setFilterStage] = useState<string>("todos");
  const [searchTerm, setSearchTerm] = useState("");
  const [copiedScriptId, setCopiedScriptId] = useState<string | null>(null);

  // Modal de Nova Oportunidade
  const [isNewOppModalOpen, setIsNewOppModalOpen] = useState(false);
  const [newOppName, setNewOppName] = useState("");
  const [newOppCompany, setNewOppCompany] = useState("");
  const [newOppChannel, setNewOppChannel] = useState<"whatsapp" | "instagram" | "linkpage" | "indicacao" | "outro">("whatsapp");
  const [newOppNeed, setNewOppNeed] = useState("");
  const [newOppNextAction, setNewOppNextAction] = useState("");
  const [newOppNextDate, setNewOppNextDate] = useState("Hoje");
  const [newOppValue, setNewOppValue] = useState("");

  // Top Operational KPIs
  const totalOpps = opportunities.length;
  const inAttentionCount = opportunities.filter((o) => o.stage === "atendimento").length;
  const inProposalCount = opportunities.filter((o) => o.stage === "proposta").length;
  const missingNextActionCount = opportunities.filter(
    (o) => !o.nextAction || o.nextAction === "Pendente" || o.hasMissingAction
  ).length;

  const handleCopyScript = (script: CommercialScript) => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(script.templateText);
      setCopiedScriptId(script.id);
      setTimeout(() => {
        setCopiedScriptId(null);
      }, 2000);
    }
  };

  const handleAdvanceStage = (id: string) => {
    setOpportunities((prev) =>
      prev.map((opp) => {
        if (opp.id !== id) return opp;
        const currentIdx = PIPELINE_STAGES.findIndex((s) => s.id === opp.stage);
        if (currentIdx >= 0 && currentIdx < PIPELINE_STAGES.length - 2) {
          const nextStage = PIPELINE_STAGES[currentIdx + 1].id;
          return {
            ...opp,
            stage: nextStage,
            daysInStage: 0,
            hasMissingAction: !opp.nextAction || opp.nextAction === "Pendente",
          };
        }
        return opp;
      })
    );
  };

  const handleMarkWon = (id: string) => {
    setOpportunities((prev) =>
      prev.map((opp) =>
        opp.id === id
          ? {
              ...opp,
              stage: "ganho",
              nextAction: "Onboarding e alinhamento de início de projeto",
              nextActionDate: "Concluído",
              hasMissingAction: false,
              hasOverdueAction: false,
            }
          : opp
      )
    );
  };

  const handleMarkLost = (id: string, reasonCategory: string) => {
    setOpportunities((prev) =>
      prev.map((opp) =>
        opp.id === id
          ? {
              ...opp,
              stage: "perdido",
              nextAction: "Arquivado",
              nextActionDate: "-",
              lossReasonCategory: reasonCategory,
              hasMissingAction: false,
              hasOverdueAction: false,
            }
          : opp
      )
    );
  };

  const handleCreateOpportunity = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newOppName.trim() || !newOppNextAction.trim()) return;

    const channelLabels: Record<string, string> = {
      whatsapp: "WhatsApp Direto",
      instagram: "Direct Instagram",
      linkpage: "Formulário Link Page",
      indicacao: "Indicação Direta",
      outro: "Outro Canal",
    };

    const newOpp: CommercialOpportunity = {
      id: `opp-${Date.now()}`,
      contactName: newOppName.trim(),
      companyOrNiche: newOppCompany.trim() || undefined,
      channel: newOppChannel,
      channelLabel: channelLabels[newOppChannel] || "WhatsApp",
      stage: "novo",
      initialNeed: newOppNeed.trim() || "Primeiro contato comercial recebido.",
      nextAction: newOppNextAction.trim(),
      nextActionDate: newOppNextDate.trim() || "Hoje",
      daysInStage: 0,
      valueEstimate: newOppValue.trim() || undefined,
      hasOverdueAction: false,
      hasMissingAction: false,
      createdAt: new Date().toISOString().split("T")[0],
    };

    setOpportunities((prev) => [newOpp, ...prev]);
    setIsNewOppModalOpen(false);
    setNewOppName("");
    setNewOppCompany("");
    setNewOppNeed("");
    setNewOppNextAction("");
    setNewOppValue("");
  };

  const filteredOpportunities = opportunities.filter((opp) => {
    const matchStage = filterStage === "todos" || opp.stage === filterStage;
    const matchSearch =
      opp.contactName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (opp.companyOrNiche && opp.companyOrNiche.toLowerCase().includes(searchTerm.toLowerCase())) ||
      opp.initialNeed.toLowerCase().includes(searchTerm.toLowerCase());
    return matchStage && matchSearch;
  });

  return (
    <Panel className="space-y-6">
      {/* Cabeçalho do Pipeline de Oportunidades */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[var(--mz-card-border)]">
        <div>
          <Eyebrow>Marco Zero · Mês 07</Eyebrow>
          <h3 className="text-xl font-bold text-[var(--mz-text)] mt-1 flex items-center gap-2">
            Oportunidades em Movimento
            <Badge tone="gold">Operação Comercial Enxuta</Badge>
          </h3>
          <p className="text-xs text-[var(--mz-muted)] mt-1">
            Captação, triagem ágil e acompanhamento responsável para <strong className="text-[var(--mz-text)]">{brandName}</strong> sem burocracia de CRM corporativo.
          </p>
        </div>

        {/* Seletor de Áreas do Painel */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] overflow-x-auto">
          <button
            type="button"
            onClick={() => setActiveArea("pipeline")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "pipeline"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Kanban className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            1. Quadro do Pipeline
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("respostas")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "respostas"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <MessageSquare className="w-3.5 h-3.5" />
            2. Manual de Respostas
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("perdas")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "perdas"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <TrendingDown className="w-3.5 h-3.5" />
            3. Motivos de Perda & M08
          </button>
          <button
            type="button"
            onClick={() => setActiveArea("compliance")}
            className={`px-3 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer whitespace-nowrap flex items-center gap-1.5 ${
              activeArea === "compliance"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <ShieldCheck className="w-3.5 h-3.5" />
            4. Follow-up & Compliance
          </button>
        </div>
      </div>

      {/* Cockpit de Indicadores Rápidos de Topo */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Total Registradas
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">{totalOpps}</span>
            <Users className="w-4 h-4 text-[var(--mz-gold-text)]" />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">Oportunidades em carteira ativa</p>
        </div>

        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Em Atendimento
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">{inAttentionCount}</span>
            <Clock className="w-4 h-4 text-[var(--mz-gold-text)]" />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">Conversas e triagem em curso</p>
        </div>

        <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
            Em Proposta / Decisão
          </span>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-bold text-[var(--mz-text)]">{inProposalCount}</span>
            <FileText className="w-4 h-4 text-[var(--mz-gold-text)]" />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">Aguardando aceite ou decisão</p>
        </div>

        <div
          className={`p-3.5 rounded-xl border space-y-1 transition-all ${
            missingNextActionCount > 0
              ? "bg-[var(--mz-rose-soft)]/20 border-[var(--mz-rose)]/40"
              : "bg-[var(--mz-subtle)] border-[var(--mz-card-border)]"
          }`}
        >
          <span
            className={`text-[10px] font-bold uppercase tracking-wider block ${
              missingNextActionCount > 0 ? "text-[var(--mz-rose-text)]" : "text-[var(--mz-muted)]"
            }`}
          >
            Sem Próxima Ação
          </span>
          <div className="flex items-baseline justify-between">
            <span
              className={`text-2xl font-bold ${
                missingNextActionCount > 0 ? "text-[var(--mz-rose-text)]" : "text-[var(--mz-text)]"
              }`}
            >
              {missingNextActionCount}
            </span>
            <AlertCircle
              className={`w-4 h-4 ${
                missingNextActionCount > 0 ? "text-[var(--mz-rose-text)]" : "text-[var(--mz-muted)]"
              }`}
            />
          </div>
          <p className="text-[11px] text-[var(--mz-muted)]">
            {missingNextActionCount > 0 ? "Requer definição imediata!" : "Todas têm próxima ação"}
          </p>
        </div>
      </div>

      {/* ÁREA 1: QUADRO DO PIPELINE VISUAL (KANBAN) */}
      {activeArea === "pipeline" && (
        <div className="space-y-4">
          {/* Barra de Ações do Kanban */}
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
            <div className="flex items-center gap-2 flex-1 max-w-md">
              <div className="relative flex-1">
                <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--mz-muted)]" />
                <input
                  type="text"
                  placeholder="Buscar contato, empresa ou necessidade..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 text-xs rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] placeholder-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
                />
              </div>

              <select
                value={filterStage}
                onChange={(e) => setFilterStage(e.target.value)}
                className="px-2.5 py-1.5 text-xs rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)] cursor-pointer"
              >
                <option value="todos">Todos os Estágios</option>
                {PIPELINE_STAGES.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>

            <button
              type="button"
              onClick={() => setIsNewOppModalOpen(true)}
              className="px-3.5 py-1.5 text-xs rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-bold hover:brightness-110 transition-all cursor-pointer flex items-center justify-center gap-1.5 shrink-0"
            >
              <Plus className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              Nova Oportunidade
            </button>
          </div>

          {/* Kanban Board Horizontal */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3.5 items-start">
            {PIPELINE_STAGES.map((stageConfig) => {
              const stageOpps = filteredOpportunities.filter((o) => o.stage === stageConfig.id);

              return (
                <div
                  key={stageConfig.id}
                  className="rounded-2xl bg-[var(--mz-subtle)]/50 border border-[var(--mz-card-border)] p-3 space-y-3 min-h-[460px] flex flex-col justify-between"
                >
                  {/* Cabeçalho da Coluna */}
                  <div className="space-y-1.5 pb-2.5 border-b border-[var(--mz-rule)]">
                    <div className="flex items-center justify-between gap-1">
                      <span className="text-xs font-bold text-[var(--mz-text)] truncate">
                        {stageConfig.name}
                      </span>
                      <span className="w-5 h-5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-center justify-center text-[10px] font-bold text-[var(--mz-muted)] shrink-0">
                        {stageOpps.length}
                      </span>
                    </div>

                    <p className="text-[10px] text-[var(--mz-muted)] line-clamp-2 leading-relaxed">
                      <strong>Saída:</strong> {stageConfig.exitCriteria}
                    </p>
                  </div>

                  {/* Cards de Oportunidades */}
                  <div className="space-y-2.5 flex-1 overflow-y-auto max-h-[520px] pr-0.5">
                    {stageOpps.length === 0 ? (
                      <div className="py-8 text-center text-[11px] text-[var(--mz-muted)] border border-dashed border-[var(--mz-rule)] rounded-xl">
                        Nenhuma oportunidade nesta etapa.
                      </div>
                    ) : (
                      stageOpps.map((opp) => {
                        const isMissingAction = !opp.nextAction || opp.nextAction === "Pendente";

                        return (
                          <div
                            key={opp.id}
                            className={`p-3 rounded-xl border transition-all space-y-2 bg-[var(--mz-surface)] ${
                              isMissingAction
                                ? "border-[var(--mz-rose)]/50 shadow-sm"
                                : "border-[var(--mz-card-border)] hover:border-[var(--mz-gold)]/40"
                            }`}
                          >
                            <div className="flex items-start justify-between gap-1.5">
                              <div className="min-w-0">
                                <h5 className="text-xs font-bold text-[var(--mz-text)] truncate">
                                  {opp.contactName}
                                </h5>
                                {opp.companyOrNiche && (
                                  <p className="text-[10px] text-[var(--mz-muted)] truncate">
                                    {opp.companyOrNiche}
                                  </p>
                                )}
                              </div>
                              <span className="text-[9px] px-1.5 py-0.5 rounded font-medium bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] border border-[var(--mz-rule)] shrink-0">
                                {opp.channelLabel}
                              </span>
                            </div>

                            <p className="text-[11px] text-[var(--mz-muted)] line-clamp-2 leading-relaxed">
                              {opp.initialNeed}
                            </p>

                            {/* Próxima Ação Obrigatória */}
                            <div
                              className={`p-2 rounded-lg text-[10px] space-y-1 ${
                                isMissingAction
                                  ? "bg-[var(--mz-rose-soft)]/30 border border-[var(--mz-rose)]/40 text-[var(--mz-rose-text)]"
                                  : "bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-text)]"
                              }`}
                            >
                              <div className="flex items-center justify-between">
                                <span className="font-bold flex items-center gap-1 uppercase tracking-wider text-[9px]">
                                  <ArrowRight className="w-2.5 h-2.5 text-[var(--mz-gold-text)]" />
                                  Próxima Ação:
                                </span>
                                <span className="font-semibold text-[var(--mz-muted)]">
                                  {opp.nextActionDate}
                                </span>
                              </div>
                              <p className="font-medium truncate">
                                {opp.nextAction || "Definição de próxima ação pendente!"}
                              </p>
                            </div>

                            {/* Informações de Perda se aplicável */}
                            {opp.stage === "perdido" && opp.lossReasonCategory && (
                              <div className="p-1.5 rounded bg-[var(--mz-rose-soft)]/20 border border-[var(--mz-rose)]/30 text-[10px] text-[var(--mz-rose-text)]">
                                <strong>Motivo:</strong> {opp.lossReasonCategory}
                              </div>
                            )}

                            {/* Controles de Ação no Card */}
                            <div className="pt-1 flex items-center justify-between gap-1 border-t border-[var(--mz-rule)]/60 text-[10px]">
                              <span className="text-[var(--mz-muted)]">
                                {opp.daysInStage === 0 ? "Hoje" : `${opp.daysInStage}d na etapa`}
                              </span>

                              <div className="flex items-center gap-1">
                                {opp.stage !== "ganho" && opp.stage !== "perdido" && (
                                  <>
                                    <button
                                      type="button"
                                      title="Avançar etapa"
                                      onClick={() => handleAdvanceStage(opp.id)}
                                      className="p-1 rounded hover:bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] cursor-pointer"
                                    >
                                      <ChevronRight className="w-3.5 h-3.5" />
                                    </button>
                                    <button
                                      type="button"
                                      title="Marcar como Ganho"
                                      onClick={() => handleMarkWon(opp.id)}
                                      className="p-1 rounded hover:bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] cursor-pointer"
                                    >
                                      <CheckCircle2 className="w-3.5 h-3.5" />
                                    </button>
                                    <button
                                      type="button"
                                      title="Marcar como Perdido"
                                      onClick={() =>
                                        handleMarkLost(
                                          opp.id,
                                          "Sem retorno após follow-up completo"
                                        )
                                      }
                                      className="p-1 rounded hover:bg-[var(--mz-subtle)] text-[var(--mz-rose-text)] cursor-pointer"
                                    >
                                      <X className="w-3.5 h-3.5" />
                                    </button>
                                  </>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ÁREA 2: MANUAL DE RESPOSTAS COMERCIAIS */}
      {activeArea === "respostas" && (
        <div className="space-y-4">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <MessageSquare className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Manual de Respostas Padronizadas (Playbook Comercial de 1 Clique)
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                Mensagens prontas para as 10 situações comerciais mais comuns. Use o botão <strong>Copiar Mensagem</strong> para levar o texto adaptado ao seu WhatsApp ou Direct em segundos, mantendo padrão profissional e reduzindo o tempo de resposta da sua operação.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {COMMERCIAL_SCRIPTS.map((script) => {
              const isCopied = copiedScriptId === script.id;

              return (
                <div
                  key={script.id}
                  className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-3 flex flex-col justify-between"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <h5 className="text-sm font-bold text-[var(--mz-text)]">
                        {script.title}
                      </h5>
                      <span className="text-[10px] px-2 py-0.5 rounded-full font-medium bg-[var(--mz-surface)] text-[var(--mz-gold-text)] border border-[var(--mz-rule)] shrink-0">
                        {script.channelSuggested}
                      </span>
                    </div>

                    <div className="text-[11px] space-y-1 text-[var(--mz-muted)]">
                      <p>
                        <strong>Quando usar:</strong> {script.situation}
                      </p>
                      <p>
                        <strong>Objetivo:</strong> {script.objective}
                      </p>
                    </div>

                    {/* Bloco de Mensagem */}
                    <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-xs text-[var(--mz-text)] whitespace-pre-wrap leading-relaxed select-all">
                      {script.templateText}
                    </div>
                  </div>

                  <div className="pt-2 flex items-center justify-between border-t border-[var(--mz-rule)]">
                    <div className="flex items-center gap-1.5 flex-wrap">
                      {script.tags.map((t) => (
                        <span
                          key={t}
                          className="text-[9px] px-1.5 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)] border border-[var(--mz-rule)]"
                        >
                          #{t}
                        </span>
                      ))}
                    </div>

                    <button
                      type="button"
                      onClick={() => handleCopyScript(script)}
                      className={`px-3 py-1.5 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                        isCopied
                          ? "bg-[var(--mz-gold)] text-black shadow-sm"
                          : "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] hover:brightness-110"
                      }`}
                    >
                      {isCopied ? (
                        <>
                          <Check className="w-3.5 h-3.5" />
                          Copiado!
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          Copiar Mensagem
                        </>
                      )}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ÁREA 3: RELATÓRIO DE MOTIVOS DE PERDA & INSUMOS M08 */}
      {activeArea === "perdas" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <TrendingDown className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Relatório Factual de Perdas Comerciais (Insumos para o Mês 08)
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                No Marco Zero, uma oportunidade perdida não é um fracasso sem sentido: é o dado mais valioso para redesenhar a oferta no <strong>Mês 08 (Oferta, Pacote e Preço)</strong>. Sem categorizar as perdas com rigor factual, qualquer mudança futura de preço ou escopo seria apenas adivinhação.
              </p>
            </div>
          </div>

          {/* Gráfico de Barras / Distribuição */}
          <div className="space-y-3">
            <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-muted)]">
              Distribuição dos 8 Motivos de Perda no Período
            </h5>

            <div className="space-y-3">
              {LOSS_REASONS_METRICS.map((reason) => (
                <div
                  key={reason.id}
                  className="p-3.5 rounded-xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-2"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 text-xs">
                    <span className="font-bold text-[var(--mz-text)]">
                      {reason.category}
                    </span>
                    <span className="text-[11px] font-semibold text-[var(--mz-gold-text)]">
                      {reason.count} oportunidades ({reason.percentage}%)
                    </span>
                  </div>

                  {/* Barra de Progresso Sóbria */}
                  <div className="w-full h-2 rounded-full bg-[var(--mz-rule)] overflow-hidden">
                    <div
                      className="h-full bg-[var(--mz-gold)] rounded-full transition-all duration-500"
                      style={{ width: `${reason.percentage}%` }}
                    />
                  </div>

                  <p className="text-[11px] text-[var(--mz-muted)]">
                    {reason.description}
                  </p>

                  <div className="p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-text)] space-y-0.5">
                    <strong className="text-[var(--mz-gold-text)]">
                      Aprendizado para o Mês 08 (Oferta & Preço):
                    </strong>{" "}
                    {reason.feedToMonth8Lesson}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Card de Conexão com o Mês 8 */}
          <div className="p-4 rounded-2xl bg-[var(--mz-gold-soft)]/20 border border-[var(--mz-gold)]/40 space-y-2">
            <div className="flex items-center gap-2">
              <ArrowRight className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <h5 className="text-sm font-bold text-[var(--mz-gold-text)]">
                Como as perdas do Mês 7 alimentam a reestruturação da oferta no Mês 8
              </h5>
            </div>
            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
              O Mês 08 tratará de <em>Oferta, Pacote e Preço</em>. As 3 regras de transição estabelecidas pelo pipeline comercial são:
              <br />
              1. <strong>Se &gt;30% das perdas forem por preço:</strong> não reduza a margem — revise a ancoragem, divida o escopo em módulos menores ou ofereça parcelamento estendido.
              <br />
              2. <strong>Se &gt;20% das perdas forem por escopo não atendido:</strong> crie pacotes adicionais (Add-ons) com precificação independente para capturar esse público sem inflar a oferta central.
              <br />
              3. <strong>Se &gt;30% das perdas forem por silêncio após proposta:</strong> ajuste o prazo de resposta do primeiro contato e reduza a densidade de páginas da proposta comercial.
            </p>
          </div>
        </div>
      )}

      {/* ÁREA 4: ROTINA DE FOLLOW-UP & COMPLIANCE */}
      {activeArea === "compliance" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] flex items-start gap-3">
            <ShieldCheck className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1 text-xs">
              <h4 className="font-bold text-[var(--mz-text)]">
                Rotina Diária de 15 Minutos & Conformidade Ética
              </h4>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                Um pipeline enxuto funciona pela consistência de pequenos hábitos diários, respeitando as diretrizes da ANPD (Resolução CD/ANPD nº 2/2022 para agentes de pequeno porte) e a política comercial do WhatsApp Business.
              </p>
            </div>
          </div>

          {/* Grid de 3 Blocos */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Bloco 1: Rotina Diária */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-3">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                  Rotina Diária (15 min)
                </h5>
              </div>

              <ul className="text-xs space-y-2 text-[var(--mz-muted)]">
                <li className="flex items-start gap-1.5">
                  <span className="w-4 h-4 rounded-full bg-[var(--mz-gold)] text-black flex items-center justify-center text-[10px] font-bold shrink-0 mt-0.5">
                    1
                  </span>
                  <span>
                    <strong>Registrar entradas:</strong> anotar novas mensagens de WhatsApp, Direct ou Link Page na coluna &apos;Novo&apos;.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <span className="w-4 h-4 rounded-full bg-[var(--mz-gold)] text-black flex items-center justify-center text-[10px] font-bold shrink-0 mt-0.5">
                    2
                  </span>
                  <span>
                    <strong>Executar follow-ups de hoje:</strong> enviar os roteiros previstos para as propostas que completaram 48h ou 5 dias.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <span className="w-4 h-4 rounded-full bg-[var(--mz-gold)] text-black flex items-center justify-center text-[10px] font-bold shrink-0 mt-0.5">
                    3
                  </span>
                  <span>
                    <strong>Atualizar a próxima ação:</strong> nenhum card pode terminar o dia sem data e próxima tarefa preenchidas.
                  </span>
                </li>
              </ul>
            </div>

            {/* Bloco 2: Regras do WhatsApp Business */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-3">
              <div className="flex items-center gap-2">
                <Phone className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                  WhatsApp Business Policy
                </h5>
              </div>

              <ul className="text-xs space-y-2 text-[var(--mz-muted)]">
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Consentimento prévio (Opt-in):</strong> somente inicie conversa comercial com quem solicitou ou autorizou o contato formalmente.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Respeito imediato ao Opt-out:</strong> se o contato pedir para não ser chamado, encerre no ato e confirme com o Roteiro 10.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Limite de 3 contatos:</strong> nunca ultrapasse 3 tentativas de follow-up para evitar denúncias de spam e bloqueio do número.
                  </span>
                </li>
              </ul>
            </div>

            {/* Bloco 3: Diretrizes ANPD / LGPD */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/70 border border-[var(--mz-card-border)] space-y-3">
              <div className="flex items-center gap-2">
                <Lock className="w-4 h-4 text-[var(--mz-gold-text)]" />
                <h5 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                  Conformidade ANPD (Pequeno Porte)
                </h5>
              </div>

              <ul className="text-xs space-y-2 text-[var(--mz-muted)]">
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Princípio da Minimização:</strong> não solicite CPF, endereço ou dados financeiros no primeiro atendimento. Peça apenas o necessário para triar.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Finalidade Clara:</strong> informe com sobriedade que os dados de contato são utilizados estritamente para o alinhamento da proposta.
                  </span>
                </li>
                <li className="flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    <strong>Sem compartilhamento com terceiros:</strong> nunca venda, repasse ou transfira os números de clientes sem consentimento formal por escrito.
                  </span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* MODAL: NOVA OPORTUNIDADE */}
      {isNewOppModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-card-border)] shadow-xl p-5 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)]">
              <h4 className="text-sm font-bold text-[var(--mz-text)] flex items-center gap-2">
                <Plus className="w-4 h-4 text-[var(--mz-gold-text)]" />
                Registrar Nova Oportunidade
              </h4>
              <button
                type="button"
                onClick={() => setIsNewOppModalOpen(false)}
                className="p-1 rounded hover:bg-[var(--mz-subtle)] text-[var(--mz-muted)] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleCreateOpportunity} className="space-y-3 text-xs">
              <div>
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                  Nome do Contato *
                </label>
                <input
                  type="text"
                  required
                  placeholder="Ex: Dra. Juliana Santos"
                  value={newOppName}
                  onChange={(e) => setNewOppName(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                  Empresa, Cargo ou Nicho
                </label>
                <input
                  type="text"
                  placeholder="Ex: Consultoria em TI / Autônomo"
                  value={newOppCompany}
                  onChange={(e) => setNewOppCompany(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Canal de Origem
                  </label>
                  <select
                    value={newOppChannel}
                    onChange={(e) => setNewOppChannel(e.target.value as any)}
                    className="w-full px-2.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  >
                    <option value="whatsapp">WhatsApp Direto</option>
                    <option value="instagram">Direct Instagram</option>
                    <option value="linkpage">Formulário Link Page</option>
                    <option value="indicacao">Indicação Direta</option>
                    <option value="outro">Outro Canal</option>
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Estimativa de Valor
                  </label>
                  <input
                    type="text"
                    placeholder="Ex: R$ 2.500"
                    value={newOppValue}
                    onChange={(e) => setNewOppValue(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>
              </div>

              <div>
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                  Necessidade Inicial / Situação
                </label>
                <textarea
                  rows={2}
                  placeholder="Ex: Quer organizar posicionamento e estruturar Link Page para atrair clientes de maior ticket."
                  value={newOppNeed}
                  onChange={(e) => setNewOppNeed(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Próxima Ação Obrigatória *
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="Ex: Enviar Roteiro 1 de acolhimento"
                    value={newOppNextAction}
                    onChange={(e) => setNewOppNextAction(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-[var(--mz-muted)] mb-1">
                    Data da Ação
                  </label>
                  <input
                    type="text"
                    placeholder="Ex: Hoje, Amanhã, 06/Nov"
                    value={newOppNextDate}
                    onChange={(e) => setNewOppNextDate(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>
              </div>

              <div className="pt-2 flex items-center justify-end gap-2 border-t border-[var(--mz-rule)]">
                <button
                  type="button"
                  onClick={() => setIsNewOppModalOpen(false)}
                  className="px-3 py-1.5 rounded-xl border border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] font-semibold cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-bold hover:brightness-110 transition-all cursor-pointer"
                >
                  Adicionar ao Pipeline
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Panel>
  );
}
