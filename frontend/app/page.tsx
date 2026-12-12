"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence, Variants } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronDown,
  Copy,
  Crosshair,
  Database,
  FileSearch,
  Globe2,
  Lock,
  Minus,
  Radar,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  X,
} from "lucide-react";
import { XRayDemoCard } from "@/components/landing/XRayDemoCard";
import { AntigravityAmbientCanvas } from "@/components/landing/AntigravityAmbientCanvas";
import { RealTimeViewsSimulator } from "@/components/landing/RealTimeViewsSimulator";
import { InlineMarketXRay } from "@/components/landing/InlineMarketXRay";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";

const logoPathVariants: Variants = {
  hidden: { pathLength: 0, strokeOpacity: 0 },
  visible: {
    pathLength: 1,
    strokeOpacity: 1,
    transition: {
      pathLength: { duration: 1.15, ease: "easeInOut" },
      strokeOpacity: { duration: 0.25, ease: "easeOut" },
    },
  },
};

const MarcoZeroMark = ({
  className = "w-6 h-6",
  animated = false,
  strokeColor = "#8A6832",
}: {
  className?: string;
  animated?: boolean;
  strokeColor?: string;
}) => (
  <svg
    viewBox="340 360 380 380"
    className={`overflow-visible ${className}`}
    aria-hidden="true"
  >
    <g fill="none">
      {animated ? (
        <>
          <motion.path
            variants={logoPathVariants}
            initial="hidden"
            animate="visible"
            stroke={strokeColor}
            strokeWidth="15"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="drop-shadow-[0_0_16px_rgba(199,169,111,0.5)]"
            d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
          />
          <motion.polygon
            variants={logoPathVariants}
            initial="hidden"
            animate="visible"
            stroke={strokeColor}
            strokeWidth="15"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="drop-shadow-[0_0_16px_rgba(199,169,111,0.5)]"
            points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
          />
        </>
      ) : (
        <>
          <path
            stroke={strokeColor}
            strokeWidth="16"
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
          />
          <polygon
            stroke={strokeColor}
            strokeWidth="16"
            strokeLinecap="round"
            strokeLinejoin="round"
            points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
          />
        </>
      )}
    </g>
  </svg>
);

const ENGINEERING_ENGINES = [
  {
    code: "01 / PESQUISA PRISMA",
    icon: Database,
    title: "Pesquisa real em 9 fontes públicas. Zero achismo.",
    description:
      "Enquanto o mercado cria personas do zero, o Marco Zero lê o que seu comprador escreve de verdade em 9 canais públicos, separa os comentários por tema sem expor dados pessoais e cruza tudo com a realidade do seu segmento no Brasil.",
    tags: [
      "YouTube & Reclame Aqui",
      "Amazon & Reddit",
      "Google SEO & GMN",
      "X, IG & TikTok",
    ],
  },
  {
    code: "02 / PROVA E CONFERÊNCIA",
    icon: ShieldAlert,
    title: "Cada afirmação ligada a uma fala real — nada de texto genérico.",
    description:
      "Toda conclusão traz um código [E001] que leva à fala real onde ela nasceu. Antes de fechar o estudo, o sistema revisa e descarta frases vazias que não têm prova nem ajudam na venda.",
    tags: [
      "Provas Clicáveis [E001]",
      "Zero Frase Vazia",
      "Revisão de Objeções",
      "Estudo em PDF",
    ],
  },
  {
    code: "03 / RADAR DE MERCADO 24H",
    icon: Globe2,
    title: "Veja no Brasil o que ainda está subindo nos EUA, Europa e Ásia.",
    description:
      "Acompanhamento diário de fontes reais (Google Trends BR, notícias, YouTube e estudos publicados) junto com o radar internacional — mostrando com meses de antecedência o que começa a funcionar lá fora antes de virar modinha aqui.",
    tags: [
      "Fontes Reais 24h",
      "Sinais EUA / EU / Ásia",
      "Estudos Publicados",
      "Calendário 12 Meses",
    ],
  },
  {
    code: "04 / ESTÚDIO 50/50 & SWIPE FILE",
    icon: BookOpen,
    title: `${SWIPE_VERIFIED_FLOOR}+ cartas clássicas de resposta direta — moldadas para a sua voz.`,
    description:
      "O sistema escolhe a estrutura certa para o momento do seu cliente e evita repetir o mesmo formato. O Estúdio monta 50% com estrutura testada e evidências reais, e deixa 50% em aberto para você colocar seu caso, sua prova e seu jeito de falar.",
    tags: [
      `${SWIPE_VERIFIED_FLOOR}+ Estruturas Verificadas`,
      "Momento do Comprador",
      "Sem Repetição",
      "Estúdio Autoral 50/50",
    ],
  },
  {
    code: "05 / REGRAS DO CONSELHO & WHATSAPP",
    icon: Scale,
    title: "Proteção contra clichês de IA, regras de conselho e cliques no WhatsApp.",
    description:
      "A revisão automática barra frases robóticas de IA, respeita as regras do seu conselho (CFM, CFO, OAB, CRP, CFC, CVM e CONAR) e usa links rastreáveis no WhatsApp para mostrar qual conteúdo gerou conversa e venda.",
    tags: [
      "Sem Clichê de IA",
      "CFM · CFO · OAB · CONAR",
      "Cliques no WhatsApp",
      "Atualização Contínua",
    ],
  },
];

const FASCINATION_BULLETS = [
  {
    code: "F-01",
    text: "A frase exata que seu comprador escreve no YouTube ou no Reclame Aqui às 23h — minutos antes de desistir do orçamento do seu concorrente.",
  },
  {
    code: "F-02",
    text: "Quais promessas do seu segmento já saturaram e só fazem seu negócio parecer igual a todo mundo.",
  },
  {
    code: "F-03",
    text: "O ponto cego que seus concorrentes estão deixando aberto esta semana — e como explicar sua proposta para ocupar esse espaço.",
  },
  {
    code: "F-04",
    text: "O formato de conteúdo e oferta que está dando resultado nos EUA, Europa ou Ásia — adaptado para PIX, WhatsApp e regras do seu conselho no Brasil.",
  },
  {
    code: "F-05",
    text: `Qual das mais de ${SWIPE_VERIFIED_FLOOR} cartas clássicas do Swipe File conversa direto com a principal dúvida do seu público hoje.`,
  },
  {
    code: "F-06",
    text: "O filtro que barra texto com cara de IA e protege sua comunicação contra violações do CFM, CFO, OAB, CRP, CFC ou CONAR.",
  },
  {
    code: "F-07",
    text: "Qual conteúdo específico gerou clique no WhatsApp, abriu conversa real e virou cliente — além de curtidas.",
  },
  {
    code: "F-08",
    text: "A comparação mensal que avisa quando as dúvidas e objeções do seu mercado mudaram — antes que a sua agenda esvazie.",
  },
];

const MOVEMENT_LADDER = [
  {
    step: "01",
    name: "Interrupção",
    subtitle: "Os 4 segundos que param o polegar",
    detail:
      "A abertura espelha uma cena real extraída das 9 fontes públicas do seu público. O prospect para porque reconhece a própria dor — não mais uma frase pronta de IA.",
  },
  {
    step: "02",
    name: "Desconstrução",
    subtitle: "Morte do lugar-comum",
    detail:
      "Você nomeia por que a solução padrão da categoria falha — tirando a culpa do cliente e retirando seus concorrentes da mesma prateleira.",
  },
  {
    step: "03",
    name: "Autoridade",
    subtitle: "Mecanismo único + Swipe File",
    detail:
      "Uma estrutura centenária de resposta direta moldada com sua experiência e seus critérios técnicos torna sua competência tangível e incomparável.",
  },
  {
    step: "04",
    name: "Decisão",
    subtitle: "WhatsApp sem leilão de preço",
    detail:
      "Com as objeções desmontadas antes do clique, o interessado entra na conversa rastreada perguntando disponibilidade e próximos passos — não pedindo desconto.",
  },
  {
    step: "05",
    name: "Composição",
    subtitle: "Flywheel & Estudo Delta",
    detail:
      "Cada conversa e venda alimenta a atribuição da plataforma, recalibrando quais ganchos e estruturas trazem clientes de maior margem.",
  },
];

const COMPARISON_ROWS = [
  {
    feature:
      "Pesquisa real de público em 9 fontes públicas (YouTube, Reclame Aqui, Amazon, Reddit, Google, GMN, X, IG, TikTok)",
    mz: true,
    gpt: false,
    agency: "Opinião de reunião sem coleta auditada",
  },
  {
    feature:
      "Proveniência clicável [E001], Agente Red Team falsificacionista e auditoria estatística (Anexo H)",
    mz: true,
    gpt: "Alucina dados sem fonte",
    agency: false,
  },
  {
    feature: `Acervo de ${SWIPE_VERIFIED_FLOOR}+ cartas clássicas do Swipe File com moldagem autoral 85/15`,
    mz: true,
    gpt: "Textos padronizados (AI Slop)",
    agency: "Fórmulas recicladas entre clientes",
  },
  {
    feature:
      "Radar Vivo 24h (Trends, Notícias, YouTube, Europe PMC DOI) + Arbitragem Internacional (EUA/EU/Ásia)",
    mz: true,
    gpt: false,
    agency: "Reage quando a trend já saturou",
  },
  {
    feature:
      "Guardião de Marca anti-IA genérica + Conformidade regulatória (CFM, CFO, OAB, CRP, CFC, CVM, CONAR)",
    mz: true,
    gpt: false,
    agency: "Revisão manual sujeita a erro",
  },
  {
    feature: "Atribuição comercial real com links rastreáveis para WhatsApp",
    mz: true,
    gpt: false,
    agency: "Relatório de curtidas e alcance",
  },
  {
    feature: "Custo mensal para operar com inteligência de categoria",
    mz: "R$ 49 a R$ 297/mês (SaaS)",
    gpt: "R$ 115/mês + 15h/sem no escuro",
    agency: "R$ 2.500 – R$ 6.000/mês",
  },
];

const SAAS_PLANS = [
  {
    id: "pro",
    legacyId: "pro",
    name: "Pro · Entrada",
    roleLabel: "Para sair do achismo hoje",
    tagline:
      "Transforme sinais reais do seu mercado em posicionamento claro, 3 decisões prioritárias por ciclo e plano mensal executável.",
    monthly: 49,
    annualTotal: 490,
    annualMonthly: 40.83,
    dailyEquivalent: "R$ 1,63/dia",
    featured: false,
    badge: "Software Self-Service",
    cta: "Começar no Pro",
    items: [
      "1 workspace completo com Memória Estratégica do seu negócio",
      "Diagnóstico de público e posicionamento baseado em evidências reais",
      "Central de Decisões com 3 oportunidades prioritárias acionáveis",
      "Radar de Mercado semanal com fontes públicas verificáveis",
      "Estúdio guiado com 20 estruturas clássicas essenciais",
    ],
  },
  {
    id: "growth",
    legacyId: "growth",
    name: "Crescimento · Especialista",
    roleLabel: "O padrão de quem domina a categoria",
    tagline:
      "A sala completa de inteligência contínua: Estudo Delta mensal, Radar 24h + Internacional, acervo integral de resposta direta e rastreio de WhatsApp.",
    monthly: 147,
    annualTotal: 1470,
    annualMonthly: 122.5,
    dailyEquivalent: "R$ 4,90/dia",
    featured: true,
    badge: "Mais Escolhido · Arsenal Completo",
    cta: "Ativar Crescimento",
    items: [
      "Até 2 workspaces com atualização mensal contínua de mercado (Estudo Delta)",
      "Radar Vivo diário 24h + sinais de lacuna competitiva e arbitragem internacional",
      `Acesso integral ao acervo verificado com mais de ${SWIPE_VERIFIED_FLOOR} cartas clássicas`,
      "Links rastreáveis de WhatsApp e atribuição comercial até a venda fechada",
      "Guardião de Marca (Brand Guard) e conformidade CFM, CFO, OAB, CRP, CFC e CONAR",
    ],
  },
  {
    id: "partner",
    legacyId: "partner",
    name: "Partner · Agências",
    roleLabel: "Escala White-Label com margem alta",
    tagline:
      "Para agências, estrategistas e consultorias que entregam inteligência proprietária para carteiras de clientes sem multiplicar horas braçais.",
    monthly: 297,
    annualTotal: 2970,
    annualMonthly: 247.5,
    dailyEquivalent: "R$ 99/marca base",
    featured: false,
    badge: "3 Marcas Inclusas · +R$ 59/marca",
    cta: "Contratar Partner",
    items: [
      "3 workspaces de clientes inclusos (+ R$ 59/mês por marca adicional, até 15)",
      "Portal de Aprovação e Colaboração externa por link sem senha para clientes",
      "Exportação White-Label de diagnósticos e planos com a identidade da sua agência",
      `Acervo completo (${SWIPE_VERIFIED_FLOOR}+ estruturas) + benchmarks anonimizados por nicho`,
      "Programa de Parceiros com indicação rastreável e segurança 2FA",
    ],
  },
];

const CONSULTING_PLAN = {
  id: "consultoria_avulsa",
  legacyId: "consultoria_anual",
  name: "Consultoria Estratégica Avulsa",
  badge: "Serviço High-Ticket · Pagamento Único · Sem Recorrência",
  price: 1000,
  tagline:
    "Quando você quer nossa mesa sênior estruturando a tese inteira da sua marca antes de escalar no software — desacoplado de qualquer assinatura mensal.",
  cta: "Contratar Consultoria · R$ 1.000",
  deliverables: [
    "Reunião individual de Alinhamento Estratégico com consultor sênior",
    "Apresentação executiva dos estudos em formato de Slides Interativos",
    "Estudo PDF 1: Público e Objeções Reais (Dores, Dúvidas e Linguagem)",
    "Estudo PDF 2: Posicionamento e Marca (Diferenciação e Regras de Comunicação)",
    "Estudo PDF 3: Linha Editorial e Plano Comercial",
    `Estudo PDF 4: Textos de Vendas e Roteiros (${SWIPE_VERIFIED_FLOOR}+ referências do acervo)`,
  ],
};

const FAQ_ITEMS = [
  {
    q: "Qual a diferença real entre o Marco Zero e usar o ChatGPT ou Claude por conta própria?",
    a: "O ChatGPT gera texto a partir de médias estatísticas genéricas — sem pesquisar o seu mercado hoje. O Marco Zero executa primeiro um estudo real em 9 fontes públicas (YouTube, Reclame Aqui, Amazon, Reddit, Google, GMN, X, IG e TikTok), audita as conclusões com um Agente Red Team, monitora tendências 24h + EUA/Europa/Ásia e só então molda estruturas do nosso Swipe File de 230+ cartas clássicas com o seu tom de voz.",
  },
  {
    q: "Não tenho tempo nem equipe de marketing. Vou conseguir operar na prática?",
    a: "Sim. O sistema segue o modelo Estúdio 50/50: metade é estrutura testada e evidências reais do seu mercado; os trechos destacados mostram onde entra a sua experiência e sua prova real — levando minutos, não horas.",
  },
  {
    q: "Atuo em área regulada (Medicina, Odontologia, Direito, Psicologia, Contabilidade). Posso usar sem risco?",
    a: "Sim. O Guardião de Marca (Brand Guard) possui regras determinísticas que bloqueiam automaticamente promessas apelativas, clichês de IA e termos vedados pelo CFM, CFO, OAB, CRP, CFC, CVM e CONAR antes mesmo da peça ir para publicação.",
  },
  {
    q: "Como funciona o teste de 7 dias e a garantia de 15 dias?",
    a: "Você pode iniciar 7 dias gratuitos em qualquer plano de software sem cadastrar cartão de crédito. Se decidir assinar e, dentro de 15 dias, entender que a ferramenta não entregou clareza e vantagem real para o seu negócio, devolvemos 100% do valor sem burocracia.",
  },
  {
    q: "Preciso assinar o software para contratar a Consultoria Estratégica Avulsa de R$ 1.000?",
    a: "Não. A Consultoria Estratégica Avulsa é um serviço independente em pagamento único (sem recorrência), ideal para quem quer nossa mesa sênior conduzindo a reunião individual, os slides e os 4 Estudos em PDF antes ou independentemente de usar o software.",
  },
  {
    q: "Posso usar o Marco Zero para clientes da minha agência?",
    a: "Sim. O plano Partner (R$ 297/mês) inclui 3 workspaces de clientes (+ R$ 59/mês por marca adicional, até 15), Portal de Aprovação por link sem senha e exportação White-Label dos diagnósticos e planos com a identidade da sua agência.",
  },
];

const AUTOPSY_STAGES = [
  {
    step: "01 · Up-Front Deal (Abertura Sem Risco)",
    original:
      "The Economist #7 abre oferecendo 3 edições gratuitas antes de pedir qualquer pagamento, desarmando a defesa natural de compradores sofisticados.",
    applied:
      "O Hero oferece imediatamente o Raio-X de Mercado gratuito sem login e sem cartão — provando valor sobre o negócio real do visitante em 30 segundos.",
  },
  {
    step: "02 · Inner Circle & Assimetria de Informação",
    original:
      "M. M. Scardino descreve o ritual de segunda-feira pela manhã dos decisores globais enquanto a maioria permanece alheia à inteligência.",
    applied:
      "A Carta Executiva contrasta o operador que acorda segunda-feira respondendo 'quanto custa?' com quem controla a narrativa por meio de dados reais.",
  },
  {
    step: "03 · Repositioning Cirúrgico + Fact Stacking (Ogilvy #43)",
    original:
      "Quebra o rótulo ('não é revista acadêmica abstrata') e substitui adjetivos promocionais por especificações técnicas verificáveis.",
    applied:
      "Mata o rótulo de 'gerador de posts de IA' e empilha fatos reais do código: 9 fontes públicas, Claim Ledger [E001], Red Team, Anexo H, Radar Internacional e Brand Guard.",
  },
  {
    step: "04 · Cascata de Fascinações (Bottom Line #6)",
    original:
      "Usa loops abertos ultra-específicos (Efeito Zeigarnik) que criam urgência intelectual de possuir aquela inteligência.",
    applied:
      "8 pontos concretos do que o assinante enxerga toda segunda-feira — de objeções às 23h no YouTube até tendências EUA/Europa/Ásia antes de saturarem no Brasil.",
  },
  {
    step: "05 · A Insistência Cética + Velvet Cord (Amex #17)",
    original:
      "'Seja tão cético quanto quiser. Duvide de cada palavra. Faça-nos provar.' + Critério seletivo de quem pertence ou não.",
    applied:
      "Abraça o trauma do comprador queimado por agências/gurus, inverte 100% do risco (Raio-X grátis + 7 dias sem cartão + 15 dias de garantia) e expõe a matemática fria da omissão.",
  },
  {
    step: "06 · Golden Thread & P.S. (Fechamento Binário)",
    original:
      "Encerra preservando a dignidade decisória do leitor e reforçando o custo de descartar uma oportunidade assimétrica.",
    applied:
      "Escolha binária + Meta-prova no P.S. revelando que a própria carta foi construída com o sistema que está sendo ofertado.",
  },
];

const ECONOMIST_50_50_TEMPLATE = `[BLOCO 1 · UP-FRONT DEAL (OFERTA DE PROVA SEM RISCO)]
Posso entregar agora — por nossa conta e sem compromisso — [AMOSTRA / DIAGNÓSTICO GRATUITO DO SEU MÉTODO] sobre [PROBLEMA CENTRAL DO SEU CLIENTE], antes de você decidir se [SEU SERVIÇO] pertence à sua rotina?

[BLOCO 2 · ASSIMETRIA & INIMIGO COMUM]
Toda semana, duas pessoas com [MESMO PONTO DE PARTIDA] colhem resultados opostos em [RESULTADO DESEJADO]. O que separa os dois lados não é esforço — é [VARIÁVEL OCULTA QUE SÓ SEU MÉTODO CONTROLA]. Enquanto a maioria insiste em [SOLUÇÃO GENÉRICA DO MERCADO], quem age com critério ocupa o espaço antes.

[BLOCO 3 · REPOSITIONING + FACT STACKING (ZERO ADJETIVO)]
Se você achou que [SEU SERVIÇO] é apenas mais um [RÓTULO COMUM QUE O MERCADO ODEIA], pare. Nosso protocolo opera sobre [FATO VERIFICÁVEL 1], [FATO VERIFICÁVEL 2] e [MECANISMO ÚNICO AUDITÁVEL].

[BLOCO 4 · INSISTÊNCIA CÉTICA + CHAMADA DE RISCO ZERO]
Seja tão cético quanto quiser. Duvide de cada linha desta mensagem — e coloque [SUA PROVA / DIAGNÓSTICO GRATUITO] à prova no seu caso real. Se não enxergar valor objetivo em [PRAZO CURTO], você não deve um centavo.`;

export default function MarcoZeroLandingPage() {
  const [isPreloading, setIsPreloading] = useState(true);
  const [billingCycle, setBillingCycle] = useState<"monthly" | "annual">("monthly");
  const [transformedCount, setTransformedCount] = useState<number>(501);
  const [activeSection, setActiveSection] = useState<string>("");
  const [scrollProgress, setScrollProgress] = useState<number>(0);
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);
  const [showPageXRay, setShowPageXRay] = useState(false);
  const [copiedPageModel, setCopiedPageModel] = useState(false);
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);
  const [checkoutUrls, setCheckoutUrls] = useState<
    Record<string, { monthly?: string | null; annual?: string | null }>
  >({});

  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", "sovereign");
    }
    const timer = setTimeout(() => {
      setIsPreloading(false);
    }, 1150);

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    fetch(`${apiUrl}/api/billing/plans`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data) return;
        const liveCount =
          typeof data.transformed_count === "number"
            ? data.transformed_count
            : data.sales_count;
        if (typeof liveCount === "number" && liveCount >= 501) {
          setTransformedCount(liveCount);
        }
        if (!data.plans) return;
        const map: Record<string, { monthly?: string | null; annual?: string | null }> = {};
        for (const p of data.plans) {
          if (p?.id && p?.checkout_urls) {
            map[p.id] = p.checkout_urls;
          }
        }
        setCheckoutUrls(map);
      })
      .catch(() => {});

    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    const sectionIds = ["assimetria", "raio-x-live", "maquina", "moldagem", "planos"];

    const updateActiveSection = () => {
      const scrollY = window.scrollY;
      const docHeight =
        document.documentElement.scrollHeight - document.documentElement.clientHeight;
      setScrollProgress(docHeight > 0 ? Math.min(100, (scrollY / docHeight) * 100) : 0);

      if (scrollY < 260) {
        setActiveSection("");
        return;
      }

      const probeY = scrollY + 180;
      let current = "";
      for (const id of sectionIds) {
        const el = document.getElementById(id);
        if (el && el.offsetTop <= probeY) {
          current = id;
        }
      }
      setActiveSection(current);
    };

    updateActiveSection();
    window.addEventListener("scroll", updateActiveSection, { passive: true });
    window.addEventListener("resize", updateActiveSection);
    return () => {
      window.removeEventListener("scroll", updateActiveSection);
      window.removeEventListener("resize", updateActiveSection);
    };
  }, []);

  const handleCopyPageModel = () => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(ECONOMIST_50_50_TEMPLATE);
      setCopiedPageModel(true);
      setTimeout(() => setCopiedPageModel(false), 2200);
    }
  };

  const consultingUrls =
    checkoutUrls[CONSULTING_PLAN.id] || checkoutUrls[CONSULTING_PLAN.legacyId];
  const consultingDirectUrl = consultingUrls?.annual || consultingUrls?.monthly;

  return (
    <div className="relative min-h-screen w-full bg-[#F3EFE6] text-[#261810] font-montserrat selection:bg-[#C7A96F] selection:text-[#090909] overflow-x-hidden">
      {/* =====================================================================
          0. PRELOADER OFICIAL SOBERANO
          ===================================================================== */}
      <AnimatePresence>
        {isPreloading && (
          <motion.div
            key="mz-logo-preloader"
            initial={{ opacity: 1 }}
            exit={{ opacity: 0, transition: { duration: 0.4, ease: "easeInOut" } }}
            onClick={() => setIsPreloading(false)}
            className="fixed inset-0 z-50 bg-[#0A0A0C] text-[#FAF8F4] flex flex-col items-center justify-center p-6 cursor-pointer"
          >
            <div className="relative flex flex-col items-center space-y-6">
              <div className="relative w-24 h-24 sm:w-28 sm:h-28 flex items-center justify-center">
                <div className="absolute inset-0 rounded-full bg-[#C7A96F]/15 blur-2xl animate-pulse" />
                <MarcoZeroMark
                  className="w-20 h-20 sm:w-24 sm:h-24"
                  animated={true}
                  strokeColor="#C7A96F"
                />
              </div>
              <div className="text-center space-y-1">
                <div className="font-abhaya text-3xl sm:text-4xl font-bold tracking-tight text-[#FAF8F4]">
                  marco zero.
                </div>
                <div className="font-mono text-[10px] uppercase tracking-[0.24em] text-[#C7A96F]/80">
                  INTELIGÊNCIA DE MERCADO & RESPOSTA DIRETA
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* =====================================================================
          0.5. CAMPO INTERATIVO AMBIENTE
          ===================================================================== */}
      <AntigravityAmbientCanvas />

      {/* =====================================================================
          1. HEADER EXECUTIVO DESKTOP + BOTTOM PILL MOBILE
          ===================================================================== */}
      <header className="hidden lg:block fixed top-0 left-0 right-0 z-40 w-full backdrop-blur-xl bg-[#F3EFE6]/90 border-b border-[#3E2B1E]/10">
        <div className="mz-shell h-16 flex items-center justify-between gap-4">
          <Link href="/" className="flex items-center gap-2.5 group shrink-0">
            <MarcoZeroMark className="w-6 h-6 transition-transform duration-300 group-hover:scale-105" />
            <span className="font-abhaya text-2xl font-bold tracking-tight text-[#090909]">
              marco zero.
            </span>
          </Link>

          <nav
            aria-label="Navegação principal"
            className="flex items-center gap-1 p-1 rounded-full bg-[#FAF8F4]/95 border border-[#3E2B1E]/12 shadow-[0_4px_20px_-8px_rgba(10,10,12,0.1)] text-xs font-medium text-[#56463A]"
          >
            {(
              [
                { id: "assimetria", label: "A Carta" },
                { id: "raio-x-live", label: "Raio-X Grátis" },
                { id: "maquina", label: "Engenharia" },
                { id: "moldagem", label: "Moldagem" },
                { id: "planos", label: "Planos" },
              ] as const
            ).map((item) => {
              const isActive = activeSection === item.id;
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  aria-current={isActive ? "location" : undefined}
                  className={`px-3.5 py-1.5 rounded-full inline-flex items-center gap-1.5 transition-all ${
                    isActive
                      ? "bg-[#111113] text-[#C7A96F] font-bold shadow-sm"
                      : "hover:bg-[#261810]/8 hover:text-[#090909]"
                  }`}
                >
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-[#C7A96F] shrink-0" />
                  )}
                  {item.label}
                </a>
              );
            })}
            <Link
              href="/seguranca"
              className="px-3.5 py-1.5 rounded-full hover:bg-[#261810]/8 hover:text-[#090909] transition-all"
            >
              Segurança
            </Link>
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            <Link
              href="/login"
              className="px-4 py-2 rounded-full text-xs font-semibold text-[#261810] hover:bg-[#3E2B1E]/8 transition-colors"
            >
              Entrar
            </Link>
            <a
              href="#raio-x-live"
              className="mz-btn-primary px-5 py-2 text-xs font-semibold inline-flex items-center gap-1.5"
            >
              Raio-X Grátis
              <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
            </a>
          </div>
        </div>

        <div className="h-[2px] w-full bg-[#3E2B1E]/6 overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-[#8A6832] to-[#C7A96F] transition-[width] duration-150 ease-out"
            style={{ width: `${scrollProgress}%` }}
          />
        </div>
      </header>

      {/* Assinatura limpa no topo mobile */}
      <div className="relative z-10 flex lg:hidden items-center justify-center pt-5 pb-1">
        <Link href="/" className="flex items-center gap-2">
          <MarcoZeroMark className="w-5 h-5" />
          <span className="font-abhaya text-xl font-bold tracking-tight text-[#090909]">
            marco zero.
          </span>
        </Link>
      </div>

      {/* Bottom Pill Mobile */}
      <nav
        aria-label="Navegação mobile"
        className="lg:hidden fixed bottom-4 left-1/2 -translate-x-1/2 z-40 w-[calc(100%-1.5rem)] max-w-md rounded-full backdrop-blur-2xl bg-[#111113]/94 text-[#FAF8F4] border border-[#C7A96F]/40 shadow-[0_20px_50px_-12px_rgba(10,10,12,0.55)] p-1.5 flex items-center justify-between gap-1"
      >
        <Link
          href="/"
          aria-label="Início Marco Zero"
          className="w-9 h-9 rounded-full bg-[#1C1C20] border border-[#C7A96F]/30 flex items-center justify-center shrink-0"
        >
          <MarcoZeroMark className="w-4 h-4" strokeColor="#C7A96F" />
        </Link>

        <div className="flex items-center gap-0.5 overflow-x-auto no-scrollbar px-1 text-[11px] font-medium text-[#FAF8F4]/80">
          {(
            [
              { id: "assimetria", label: "Carta" },
              { id: "raio-x-live", label: "Raio-X" },
              { id: "maquina", label: "Motor" },
              { id: "planos", label: "Planos" },
            ] as const
          ).map((item) => {
            const isActive = activeSection === item.id;
            return (
              <a
                key={item.id}
                href={`#${item.id}`}
                aria-current={isActive ? "location" : undefined}
                className={`px-2.5 py-1.5 rounded-full whitespace-nowrap transition-all ${
                  isActive
                    ? "bg-[#C7A96F]/22 text-[#C7A96F] font-bold"
                    : "hover:bg-[#FAF8F4]/10 hover:text-[#FAF8F4]"
                }`}
              >
                {item.label}
              </a>
            );
          })}
          <Link
            href="/login"
            className="px-2.5 py-1.5 rounded-full hover:bg-[#FAF8F4]/10 hover:text-[#FAF8F4] whitespace-nowrap transition-colors"
          >
            Entrar
          </Link>
        </div>

        <a
          href="#raio-x-live"
          className="shrink-0 px-3.5 py-2 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-[11px] font-bold inline-flex items-center gap-1 transition-all"
        >
          Raio-X
          <ArrowRight className="w-3 h-3" />
        </a>
      </nav>

      <main className="relative z-10 lg:pt-16">
        {/* ===================================================================
            2. HERO — UP-FRONT DEAL SOBERANO (CARTA Nº 7 · THE ECONOMIST)
            =================================================================== */}
        <section className="relative overflow-hidden border-b border-[#3E2B1E]/12">
          <div className="relative mz-shell pt-10 sm:pt-16 pb-14 sm:pb-22">
            <div className="max-w-[1200px] mx-auto text-center space-y-7">
              <div className="font-mono text-[11px] uppercase tracking-[0.22em] text-[#8A6832] font-bold">
                SISTEMA OPERACIONAL DE INTELIGÊNCIA DE MERCADO · POSICIONAMENTO · RESPOSTA DIRETA
              </div>

              <h1 className="font-abhaya text-[32px] sm:text-[50px] md:text-[60px] lg:text-[68px] font-bold text-[#090909] leading-[1.03] tracking-[-0.028em]">
                <span className="block">Enquanto seu mercado publica no escuro,</span>
                <span className="block text-[#8A6832]">
                  quem lê os dados reais já tomou o seu cliente.
                </span>
              </h1>

              {/* Up-Front Deal direto da Carta #7 */}
              <p className="text-base sm:text-xl text-[#3E2B1E] max-w-3xl mx-auto leading-relaxed font-normal">
                Posso gerar agora —{" "}
                <strong className="text-[#090909] font-semibold">
                  100% por nossa conta e sem cartão de crédito
                </strong>{" "}
                — um{" "}
                <strong className="text-[#8A6832] font-semibold">
                  Estudo Raio-X de Mercado em PDF
                </strong>{" "}
                sobre o seu negócio, entregando sua tese de Oceano Azul, as 3 objeções reais do seu
                comprador, um roteiro completo do Swipe File e um script de fechamento no WhatsApp...{" "}
                <span className="italic">
                  antes de você decidir se o Marco Zero pertence à sua operação?
                </span>
              </p>

              <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3.5">
                <a
                  href="#raio-x-live"
                  className="mz-btn-primary w-full sm:w-auto px-8 py-4 text-sm font-bold inline-flex items-center justify-center gap-2.5"
                >
                  <Radar className="w-4 h-4 text-[#C7A96F]" />
                  Rodar meu Raio-X de Mercado grátis agora
                  <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
                </a>
              </div>

              {/* Faixa de Lastro Factual Imersiva (Ogilvy — Engenharia Verificada) */}
              <div className="pt-10 max-w-5xl mx-auto">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5 text-left">
                  {[
                    {
                      icon: Database,
                      tag: "COLETA AO VIVO",
                      metric: "9 fontes reais",
                      label: "YouTube, Reclame Aqui, Amazon, Reddit, Google, GMN, X, IG e TikTok",
                    },
                    {
                      icon: Radar,
                      tag: "TAXONOMIA BR",
                      metric: "148+ subnichos",
                      label: "Mercado brasileiro mapeado com promessas saturadas e objeções",
                    },
                    {
                      icon: BookOpen,
                      tag: "SWIPE FILE",
                      metric: `${SWIPE_VERIFIED_FLOOR}+ cartas`,
                      label: "Acervo clássico de resposta direta com moldagem guiada 85/15",
                    },
                    {
                      icon: ShieldAlert,
                      tag: "PROVA [E001]",
                      metric: "Red Team + Anexo H",
                      label: "Evidências públicas clicáveis e auditoria estatística",
                    },
                    {
                      icon: Scale,
                      tag: "CONFORMIDADE",
                      metric: "Brand Guard",
                      label: "Anti-AI Slop + regras CFM, CFO, OAB, CRP, CFC e CONAR",
                    },
                  ].map((item, idx) => {
                    const Icon = item.icon;
                    return (
                      <motion.div
                        key={item.metric}
                        initial={{ opacity: 0, y: 16 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.45, delay: 0.15 + idx * 0.08, ease: "easeOut" }}
                        whileHover={{ y: -4 }}
                        className="group relative rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/25 hover:border-[#C7A96F]/75 p-4.5 shadow-[0_18px_40px_-20px_rgba(10,10,12,0.45)] transition-colors overflow-hidden"
                      >
                        <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-[#C7A96F]/70 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                        <div className="flex items-center justify-between gap-2 mb-3">
                          <div className="w-8 h-8 rounded-xl bg-[#C7A96F]/15 border border-[#C7A96F]/35 flex items-center justify-center text-[#C7A96F] group-hover:bg-[#C7A96F] group-hover:text-[#090909] transition-colors">
                            <Icon className="w-4 h-4" />
                          </div>
                          <span className="font-mono text-[9px] uppercase tracking-[0.16em] text-[#C7A96F]/85 font-bold">
                            {item.tag}
                          </span>
                        </div>
                        <div className="font-abhaya text-xl font-bold text-[#FAF8F4] leading-tight">
                          {item.metric}
                        </div>
                        <p className="text-[11px] text-[#FAF8F4]/72 leading-snug mt-1.5">
                          {item.label}
                        </p>
                      </motion.div>
                    );
                  })}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            3. A CARTA EXECUTIVA — ASSIMETRIA, REPOSITIONING E O INIMIGO COMUM
            =================================================================== */}
        <section
          id="assimetria"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/92"
        >
          <div className="mz-shell space-y-14">
            {/* Corpo Editorial da Carta (Estilo The Economist) */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-14 items-start">
              <div className="lg:col-span-5 lg:sticky lg:top-24 space-y-4">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  MEMORANDO AOS DECISORES · POR QUE O MERCADO MUDOU DE MÃOS
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-[1.08]">
                  A maioria das empresas não perde clientes por falta de competência. Perde por{" "}
                  <span className="text-[#8A6832]">cegueira estratégica.</span>
                </h2>
                <div className="p-5 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 space-y-2">
                  <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
                    A REGRA DA ASSIMETRIA
                  </div>
                  <p className="text-xs sm:text-sm text-[#FAF8F4]/88 leading-relaxed">
                    Quando 97% do seu mercado pede textos à mesma IA genérica ou contrata pacotes
                    padronizados de posts, todos passam a soar iguais. E quando o cliente percebe
                    que todo mundo parece igual, ele aplica o único filtro que sobra:{" "}
                    <strong className="text-[#C7A96F]">contratar o mais barato.</strong>
                  </p>
                </div>
              </div>

              <div className="lg:col-span-7 space-y-6 text-base sm:text-[17px] text-[#261810] leading-[1.78] bg-[#FFFFFF] p-7 sm:p-11 rounded-3xl border border-[#3E2B1E]/12 shadow-sm">
                <p className="font-mono text-xs uppercase tracking-[0.16em] text-[#8A6832] font-bold border-b border-[#3E2B1E]/10 pb-4">
                  Prezado(a) fundador(a), especialista ou estrategista,
                </p>

                <p>
                  Toda segunda-feira de manhã, a mesma cena silenciosa se repete no seu segmento.
                </p>

                <p>
                  Dois negócios com a mesma formação, a mesma entrega técnica e o mesmo tempo de
                  mercado abrem a semana. Um deles passa os próximos cinco dias respondendo{" "}
                  <em>“quanto custa?”</em> de curiosos no WhatsApp, refém de indicação boca a boca,
                  queimando horas em prompts soltos no ChatGPT ou pagando{" "}
                  <strong>R$ 2.500 a R$ 6.000 por mês</strong> para uma agência que entrega artes
                  alinhadas — e zero previsibilidade de caixa.
                </p>

                <p>
                  O outro abre a agenda com clientes já pré-convencidos pela própria tese. Clientes
                  que chegam citando argumentos que viram naquela semana, respeitam honorários
                  cheios e <strong>nem sequer cogitam comparar preço com o mercado comum.</strong>
                </p>

                <p className="text-[#090909] font-semibold text-lg sm:text-xl font-abhaya leading-snug border-l-4 border-[#8A6832] pl-5 py-1">
                  O que separa esses dois lados não é carisma na câmera. Não é postar três vezes ao
                  dia. E definitivamente não é sorte no algoritmo. É assimetria de informação.
                </p>

                <p>
                  Um lado opera no achismo — adivinhando temas, repetindo promessas saturadas e
                  copiando tendências quando elas já viraram ruído. O outro opera com uma{" "}
                  <strong>sala de inteligência de mercado</strong>: sabe exatamente o que o
                  comprador reclama nos bastidores, enxerga o que os concorrentes estão deixando
                  descoberto, antecipa movimentos que ainda estão subindo nos EUA, Europa e Ásia e
                  comunica usando estruturas de resposta direta testadas há décadas.
                </p>

                {/* Repositioning direto da Página 2 do The Economist */}
                <div className="p-5 sm:p-6 rounded-2xl bg-[#FAF8F4] border border-[#8A6832]/30 space-y-2.5">
                  <div className="font-mono text-[10px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                    NÃO CONFUNDA O MARCO ZERO COM O QUE VOCÊ JÁ VIU POR AÍ
                  </div>
                  <p className="text-sm sm:text-base text-[#261810] leading-relaxed">
                    Se você olhou de relance e imaginou mais um gerador de legendas com IA, um
                    calendário de posts bonitinho ou um curso de marketing disfarçado de software —{" "}
                    <strong>nada poderia estar mais distante da verdade.</strong>
                  </p>
                  <p className="text-sm text-[#56463A] leading-relaxed">
                    Esse mercado de fórmulas vazias e textos artificiais é exatamente o inimigo
                    contra o qual o Marco Zero foi construído. Aqui, a engenharia faz{" "}
                    <strong className="text-[#090909]">85% do trabalho pesado com dados reais</strong>{" "}
                    — e devolve a você o controle sobre os{" "}
                    <strong className="text-[#090909]">15% autorais</strong> que nenhuma IA e nenhum
                    concorrente conseguem clonar.
                  </p>
                </div>
              </div>
            </div>

            {/* Contraste Direto: A Ilusão do Achismo vs. A Assimetria Marco Zero */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-7 sm:p-9 rounded-3xl bg-[#EFEAE0]/90 border border-[#3E2B1E]/14 space-y-5">
                <div className="flex items-center justify-between border-b border-[#3E2B1E]/10 pb-4">
                  <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#6E5D4F] font-bold">
                    O PADRÃO COMODITIZADO (97% DO MERCADO)
                  </span>
                  <span className="px-2.5 py-1 rounded-full bg-[#3E2B1E]/10 font-mono text-[10px] text-[#56463A]">
                    Operação no Escuro
                  </span>
                </div>
                <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#261810]">
                  Prompt solto no ChatGPT, agência de likes vazios e guerra por preço
                </h3>
                <ul className="space-y-3 text-sm text-[#56463A]">
                  <li className="flex items-start gap-2.5">
                    <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                    <span>
                      Publica textos com vocabulário artificial de IA que o comprador identifica e
                      descarta em menos de 3 segundos.
                    </span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                    <span>
                      Paga R$ 2.500 a R$ 6.000/mês por calendários feitos em cima de suposições — sem
                      nunca minerar Reclame Aqui, YouTube, Amazon ou concorrentes reais.
                    </span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <Minus className="w-4 h-4 text-[#6E5D4F] shrink-0 mt-0.5" />
                    <span>
                      Repete promessas saturadas que toda a categoria já gastou — e termina
                      negociando desconto com leads desqualificados.
                    </span>
                  </li>
                </ul>
              </div>

              <div className="p-7 sm:p-9 rounded-3xl bg-[#111113] text-[#FAF8F4] border-2 border-[#C7A96F]/65 shadow-[0_28px_70px_-24px_rgba(10,10,12,0.4)] space-y-5">
                <div className="flex items-center justify-between border-b border-[#FAF8F4]/12 pb-4">
                  <span className="font-mono text-[11px] uppercase tracking-[0.14em] text-[#C7A96F] font-bold">
                    OPERAÇÃO MARCO ZERO (MODELO 85/15)
                  </span>
                  <span className="px-2.5 py-1 rounded-full bg-[#C7A96F] font-mono text-[10px] font-bold text-[#090909]">
                    Assimetria Real
                  </span>
                </div>
                <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4]">
                  Dados auditáveis de 9 fontes + Radar Global + {SWIPE_VERIFIED_FLOOR}+ cartas
                  clássicas na sua voz
                </h3>
                <ul className="space-y-3 text-sm text-[#FAF8F4]/90">
                  <li className="flex items-start gap-2.5">
                    <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                    <span>
                      Antes de sugerir uma única linha, o <strong>Motor PRISMA v3</strong> mapeia
                      seu Público, Concorrência, Posicionamento e Linha Editorial com evidências
                      clicáveis <code className="text-[#C7A96F]">[E001]</code>.
                    </span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                    <span>
                      Cruza seu estudo com <strong>mais de {SWIPE_VERIFIED_FLOOR} estruturas do Swipe File</strong>{" "}
                      e marca em dourado os trechos exatos para sua assinatura autoral — blindado
                      pelo <strong>Brand Guard</strong> contra clichês de IA e riscos regulatórios.
                    </span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <CheckCircle2 className="w-4 h-4 text-[#C7A96F] shrink-0 mt-0.5" />
                    <span>
                      Rastreia o que de fato abre conversas no <strong>WhatsApp</strong> e alimenta
                      seu <strong>Estudo Delta</strong> contínuo mês a mês.
                    </span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            4. PROVA ANTES DO COMPROMISSO — RAIO-X DE MERCADO AO VIVO EMBUTIDO
            =================================================================== */}
        <section
          id="raio-x-live"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12"
        >
          <div className="mz-shell space-y-8">
            <div className="max-w-3xl space-y-3">
              <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                PROVA DIRETA SEM RISCO · O UP-FRONT DEAL DO MARCO ZERO
              </span>
              <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                Não compre pela nossa palavra.{" "}
                <span className="text-[#8A6832]">Coloque o seu mercado na bancada agora.</span>
              </h2>
              <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
                Em vez de pedir que você acredite em promessas, abrimos uma amostra imediata da
                nossa base de 148+ subnichos brasileiros. Preencha seu segmento e veja em segundos o
                que o seu mercado está ignorando hoje.
              </p>
            </div>

            <InlineMarketXRay />
          </div>
        </section>

        {/* ===================================================================
            5. FACT STACKING DE ENGENHARIA (DAVID OGILVY / ROLLS-ROYCE #43)
            =================================================================== */}
        <section
          id="maquina"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-12">
            <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  ENGENHARIA PROPRIETÁRIA · ZERO ADJETIVO, APENAS ARQUITETURA REAL
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                  Cinco motores operando em cadeia.{" "}
                  <span className="text-[#8A6832]">
                    O rigor de uma casa de análise na palma da sua operação.
                  </span>
                </h2>
              </div>
              <p className="text-sm text-[#56463A] max-w-md leading-relaxed">
                Cada afirmação abaixo corresponde a um módulo auditável em produção dentro do Marco
                Zero — não a uma promessa de slide comercial.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {ENGINEERING_ENGINES.map((engine, idx) => {
                const Icon = engine.icon;
                const isWide = idx === 4;
                return (
                  <div
                    key={engine.code}
                    className={`rounded-3xl p-7 border shadow-sm flex flex-col justify-between space-y-6 ${
                      isWide
                        ? "md:col-span-2 lg:col-span-2 bg-[#111113] text-[#FAF8F4] border-[#C7A96F]/45"
                        : "bg-[#FFFFFF] border-[#3E2B1E]/14"
                    }`}
                  >
                    <div className="space-y-4">
                      <div className="flex items-center justify-between gap-2">
                        <div
                          className={`w-10 h-10 rounded-2xl flex items-center justify-center ${
                            isWide
                              ? "bg-[#C7A96F] text-[#090909]"
                              : "bg-[#111113] text-[#C7A96F]"
                          }`}
                        >
                          <Icon className="w-5 h-5" />
                        </div>
                        <span
                          className={`font-mono text-[11px] font-bold uppercase tracking-wider ${
                            isWide ? "text-[#C7A96F]" : "text-[#8A6832]"
                          }`}
                        >
                          {engine.code}
                        </span>
                      </div>
                      <h3
                        className={`font-abhaya text-2xl sm:text-[26px] font-bold leading-snug ${
                          isWide ? "text-[#FAF8F4]" : "text-[#090909]"
                        }`}
                      >
                        {engine.title}
                      </h3>
                      <p
                        className={`text-sm leading-relaxed ${
                          isWide ? "text-[#FAF8F4]/82" : "text-[#56463A]"
                        }`}
                      >
                        {engine.description}
                      </p>
                    </div>
                    <div
                      className={`pt-4 border-t flex flex-wrap gap-1.5 font-mono text-[10px] ${
                        isWide
                          ? "border-[#FAF8F4]/12 text-[#FAF8F4]/85"
                          : "border-[#3E2B1E]/10 text-[#56463A]"
                      }`}
                    >
                      {engine.tags.map((tag) => (
                        <span
                          key={tag}
                          className={`px-2.5 py-1 rounded-md font-semibold ${
                            isWide
                              ? "bg-[#1C1C20] border border-[#C7A96F]/30 text-[#C7A96F]"
                              : "bg-[#FAF8F4] border border-[#3E2B1E]/12"
                          }`}
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Cascata de Fascinações (Bottom Line Personal #6 × The Economist #7) */}
            <div className="rounded-3xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 p-7 sm:p-11 space-y-8 shadow-[0_32px_80px_-28px_rgba(10,10,12,0.45)]">
              <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 border-b border-[#FAF8F4]/12 pb-6">
                <div className="space-y-2 max-w-2xl">
                  <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#C7A96F] font-bold">
                    O QUE CHEGA NA SUA MESA TODA SEGUNDA-FEIRA
                  </span>
                  <h3 className="font-abhaya text-3xl sm:text-4xl font-bold text-[#FAF8F4] leading-tight">
                    Oito sinais que quem opera com o Marco Zero enxerga antes do resto da categoria:
                  </h3>
                </div>
                <a
                  href="#planos"
                  className="shrink-0 inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold transition-all self-start lg:self-auto"
                >
                  Quero esta inteligência na minha operação
                  <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {FASCINATION_BULLETS.map((item) => (
                  <div
                    key={item.code}
                    className="p-4 sm:p-5 rounded-2xl bg-[#18181C] border border-[#FAF8F4]/10 hover:border-[#C7A96F]/40 transition-colors flex items-start gap-3.5"
                  >
                    <span className="font-mono text-[11px] font-bold text-[#C7A96F] shrink-0 mt-0.5 px-2 py-0.5 rounded bg-[#C7A96F]/14 border border-[#C7A96F]/30">
                      {item.code}
                    </span>
                    <p className="text-xs sm:text-sm text-[#FAF8F4]/88 leading-relaxed">
                      {item.text}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            6. PROVA CONCRETA EM AÇÃO — MOLDAGEM DO SWIPE FILE + SIMULADOR
            =================================================================== */}
        <section
          id="moldagem"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12"
        >
          <div className="mz-shell space-y-10">
            <div className="max-w-3xl space-y-3">
              <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                MOLDAGEM AUTORAL 85/15 · SWIPE FILE EM OPERAÇÃO REAL
              </span>
              <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                Quatro mercados distintos. Quatro cartas clássicas.{" "}
                <span className="text-[#8A6832]">Zero texto genérico.</span>
              </h2>
              <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
                Alterne entre os casos abaixo e inspecione a transparência total do sistema: a
                estrutura exata do Swipe File, a citação real da audiência, o sinal do Radar e os{" "}
                <strong className="text-[#090909]">
                  trechos destacados em dourado onde entra a sua autoralidade
                </strong>
                .
              </p>
            </div>

            <XRayDemoCard />

            {/* Simulador de Roteiro (Segundo Laboratório Prático) */}
            <div id="simulador" className="scroll-mt-24 space-y-6">
              <div className="p-6 sm:p-8 rounded-3xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 shadow-[0_24px_64px_-24px_rgba(10,10,12,0.3)] flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                <div className="space-y-2 max-w-2xl">
                  <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
                    <BarChart3 className="w-3.5 h-3.5" />
                    LABORATÓRIO INTERATIVO DE MOLDAGEM
                  </div>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#FAF8F4] leading-snug">
                    Quer testar agora a força estrutural de um roteiro do seu negócio?
                  </h3>
                  <p className="text-xs sm:text-sm text-[#FAF8F4]/78 leading-relaxed">
                    Preencha os pontos de moldagem de uma das estruturas clássicas e avalie em tempo
                    real Retenção nos 4s, Identificação com a Dor, Timing, Salvamentos, Comentários
                    e Potencial de Conversão.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setIsSimulatorOpen((prev) => !prev)}
                  className="shrink-0 px-7 py-4 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center justify-center gap-2 shadow-lg transition-all cursor-pointer"
                >
                  <BarChart3 className="w-4 h-4" />
                  {isSimulatorOpen
                    ? "Ocultar laboratório de roteiro"
                    : "Abrir laboratório e testar meu roteiro"}
                  <ChevronDown
                    className={`w-4 h-4 transition-transform duration-300 ${
                      isSimulatorOpen ? "rotate-180" : ""
                    }`}
                  />
                </button>
              </div>

              <AnimatePresence initial={false}>
                {isSimulatorOpen && (
                  <motion.div
                    key="inline-views-simulator"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.4, ease: "easeInOut" }}
                    className="overflow-hidden"
                  >
                    <RealTimeViewsSimulator />
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </section>

        {/* ===================================================================
            7. JORNADA DE SOBERANIA + COMPARATIVO IMPLACÁVEL
            =================================================================== */}
        <section
          id="comparativo"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-16">
            {/* 5 Passos da Conversão Sem Desconto */}
            <div className="space-y-8">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  ARQUITETURA DE CONVERSÃO ORGÂNICA
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                  Como um desconhecido atravessa cinco estágios até chegar ao seu WhatsApp sem pedir
                  desconto.
                </h2>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
                {MOVEMENT_LADDER.map((item) => (
                  <div
                    key={item.step}
                    className="p-6 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/14 shadow-sm flex flex-col justify-between space-y-4"
                  >
                    <div className="space-y-2.5">
                      <span className="font-mono text-xs font-bold text-[#8A6832]">
                        ESTÁGIO {item.step}
                      </span>
                      <h3 className="font-abhaya text-2xl font-bold text-[#090909]">
                        {item.name}
                      </h3>
                      <p className="font-mono text-[10px] uppercase tracking-wider text-[#6E5D4F] font-semibold">
                        {item.subtitle}
                      </p>
                      <p className="text-xs text-[#56463A] leading-relaxed pt-1">{item.detail}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Matriz Comparativa Direta */}
            <div className="space-y-8">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  COMPARATIVO DE ENGENHARIA & CUSTO REAL
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                  Marco Zero vs. ChatGPT solto vs. Agência tradicional.
                </h2>
              </div>

              <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/15 overflow-hidden shadow-md">
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-[#3E2B1E]/12 bg-[#111113] text-[#FAF8F4]">
                        <th className="py-4 px-5 sm:px-6 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          Capacidade Real
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#C7A96F] font-bold">
                          Marco Zero
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          ChatGPT / IA Solta
                        </th>
                        <th className="py-4 px-5 text-xs font-mono uppercase tracking-wider text-[#FAF8F4]/70">
                          Agência Tradicional
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#3E2B1E]/10 text-xs sm:text-sm">
                      {COMPARISON_ROWS.map((row) => (
                        <tr key={row.feature} className="hover:bg-[#FAF8F4]/80 transition-colors">
                          <td className="py-4 px-5 sm:px-6 font-semibold text-[#261810]">
                            {row.feature}
                          </td>
                          <td className="py-4 px-5 font-bold text-[#090909]">
                            {row.mz === true ? (
                              <span className="inline-flex items-center gap-1.5 text-[#8A6832]">
                                <Check className="w-4 h-4" /> Sim, nativo
                              </span>
                            ) : (
                              <span className="font-mono text-xs text-[#8A6832] font-bold">
                                {row.mz}
                              </span>
                            )}
                          </td>
                          <td className="py-4 px-5 text-[#6E5D4F]">
                            {row.gpt === false ? (
                              <span className="text-[#6E5D4F]/60">Não possui</span>
                            ) : (
                              row.gpt
                            )}
                          </td>
                          <td className="py-4 px-5 text-[#6E5D4F]">
                            {row.agency === false ? (
                              <span className="text-[#6E5D4F]/60">Não possui</span>
                            ) : (
                              row.agency
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            8. A INSISTÊNCIA CÉTICA + MATEMÁTICA DA OMISSÃO + VELVET CORD
            (CARTA Nº 7, P. 5 + AMERICAN EXPRESS #17)
            =================================================================== */}
        <section className="py-16 sm:py-24 border-b border-[#3E2B1E]/12">
          <div className="mz-shell space-y-10">
            <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/15 p-8 sm:p-12 shadow-sm grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
              <div className="lg:col-span-7 space-y-5">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  PARA QUEM JÁ FOI QUEIMADO POR PROMESSAS VAZIAS
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-[1.08]">
                  Seja tão cético quanto quiser.{" "}
                  <span className="text-[#8A6832]">Duvide de cada palavra desta carta.</span>
                </h2>
                <div className="space-y-4 text-sm sm:text-base text-[#3E2B1E] leading-relaxed">
                  <p>
                    Se você já pagou caro por agências que entregam relatórios de alcance sem
                    clientes novos, ou já se irritou com promessas infladas no marketing digital,
                    você não está errado em desconfiar — <strong>você está lúcido.</strong>
                  </p>
                  <p>
                    É exatamente por isso que não pedimos um voto de fé. Assumimos o risco integral
                    sobre a nossa engenharia: rode o <strong>Raio-X do seu mercado de graça</strong>{" "}
                    agora, abra <strong>7 dias completos da plataforma sem cartão</strong> e, se
                    decidir assinar, ainda conta com{" "}
                    <strong>15 dias de garantia incondicional</strong>.
                  </p>
                  <p className="font-semibold text-[#090909]">
                    Agora faça a conta fria: quanto vale um único cliente que fecha com você sem
                    pedir desconto? R$ 800? R$ 3.500? R$ 15.000? O plano Crescimento completo custa{" "}
                    <span className="text-[#8A6832]">R$ 4,90 por dia</span>. O Pro custa{" "}
                    <span className="text-[#8A6832]">R$ 1,63 por dia</span>. Recusar testar um
                    sistema com risco zero quando um único contrato paga anos de inteligência não é
                    cautela — é aceitar continuar competindo de olhos vendados.
                  </p>
                </div>
              </div>

              {/* Velvet Cord (American Express #17): Para quem É e para quem NÃO É */}
              <div className="lg:col-span-5 space-y-4">
                <div className="p-6 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/45 space-y-3">
                  <div className="flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
                    <Crosshair className="w-3.5 h-3.5" />O MARCO ZERO FOI CONSTRUÍDO PARA:
                  </div>
                  <ul className="space-y-2 text-xs text-[#FAF8F4]/88 leading-relaxed">
                    <li className="flex items-start gap-2">
                      <Check className="w-3.5 h-3.5 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        Especialistas, clínicas, escritórios e consultores que entregam trabalho
                        sério e se recusam a competir por preço baixo.
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <Check className="w-3.5 h-3.5 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        Agências e estrategistas que desejam substituir achismo por estudos
                        White-Label auditáveis e elevar margem por cliente.
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <Check className="w-3.5 h-3.5 text-[#C7A96F] shrink-0 mt-0.5" />
                      <span>
                        Negócios digitais e B2B que querem previsibilidade comercial sem depender
                        apenas de leilão caro de anúncios.
                      </span>
                    </li>
                  </ul>
                </div>

                <div className="p-6 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/14 space-y-3">
                  <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#6E5D4F] font-bold">
                    FRANCAMENTE, NÃO É PARA QUEM:
                  </div>
                  <ul className="space-y-2 text-xs text-[#56463A] leading-relaxed">
                    <li className="flex items-start gap-2">
                      <X className="w-3.5 h-3.5 text-[#6E5D4F] shrink-0 mt-0.5" />
                      <span>
                        Procura botão mágico de viralização sem aplicar seus 15% autorais de
                        experiência real.
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <X className="w-3.5 h-3.5 text-[#6E5D4F] shrink-0 mt-0.5" />
                      <span>
                        Se contenta em copiar posts genéricos de IA só para cumprir tabela no feed.
                      </span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            9. PLANOS CANÔNICOS — SaaS RECORRENTE vs. CONSULTORIA AVULSA
            (100% ALINHADO A modules/billing/plans.py)
            =================================================================== */}
        <section
          id="planos"
          className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12 bg-[#FAF8F4]/95"
        >
          <div className="mz-shell space-y-12">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
              <div className="max-w-3xl space-y-3">
                <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  ESCOLHA O NÍVEL DE INTELIGÊNCIA DA SUA OPERAÇÃO
                </span>
                <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                  Menos do que um único almoço executivo — por toda a sala de inteligência.
                </h2>
                <p className="text-sm sm:text-base text-[#56463A]">
                  Comece com <strong>7 dias livres sem cartão</strong> em qualquer plano de software
                  ou contrate nossa <strong>Consultoria Estratégica Avulsa</strong> em pagamento
                  único.
                </p>
              </div>

              <div className="inline-flex items-center p-1 rounded-full bg-[#FFFFFF] border border-[#3E2B1E]/15 self-start md:self-auto shrink-0">
                <button
                  type="button"
                  onClick={() => setBillingCycle("monthly")}
                  className={`px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
                    billingCycle === "monthly"
                      ? "bg-[#111113] text-[#C7A96F]"
                      : "text-[#6E5D4F] hover:text-[#261810]"
                  }`}
                >
                  Ciclo Mensal
                </button>
                <button
                  type="button"
                  onClick={() => setBillingCycle("annual")}
                  className={`px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
                    billingCycle === "annual"
                      ? "bg-[#111113] text-[#C7A96F]"
                      : "text-[#6E5D4F] hover:text-[#261810]"
                  }`}
                >
                  Anual <span className="font-mono text-[10px] opacity-90">(2 meses grátis)</span>
                </button>
              </div>
            </div>

            {/* 3 Planos SaaS Lado a Lado — Crescimento (R$ 147) no Centro em Destaque Soberano */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch pt-4">
              {SAAS_PLANS.map((plan) => {
                const isFeatured = plan.featured;
                const displayPrice =
                  billingCycle === "annual" ? plan.annualTotal : plan.monthly;
                const planUrls = checkoutUrls[plan.id] || checkoutUrls[plan.legacyId];
                const directUrl =
                  billingCycle === "annual" ? planUrls?.annual : planUrls?.monthly;
                const trialHref = `/trial?plan=${plan.id}&cycle=${billingCycle}`;

                return (
                  <div
                    key={plan.id}
                    className={`relative rounded-3xl p-7 sm:p-8 flex flex-col justify-between space-y-7 transition-all ${
                      isFeatured
                        ? "bg-[#111113] text-[#FAF8F4] border-2 border-[#C7A96F] shadow-[0_36px_90px_-24px_rgba(10,10,12,0.5)] lg:-translate-y-2"
                        : "bg-[#FFFFFF] text-[#261810] border border-[#3E2B1E]/15 shadow-sm"
                    }`}
                  >
                    <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 z-20">
                      <span
                        className={`inline-block whitespace-nowrap px-4 py-1 rounded-full font-mono text-[10px] font-bold uppercase tracking-wider shadow-sm ${
                          isFeatured
                            ? "bg-[#C7A96F] text-[#090909]"
                            : "bg-[#FAF8F4] text-[#6E5D4F] border border-[#3E2B1E]/18"
                        }`}
                      >
                        {plan.id === "growth"
                          ? `${plan.badge} · ${transformedCount.toLocaleString("pt-BR")}+ operações`
                          : plan.badge}
                      </span>
                    </div>

                    <div className="space-y-5 pt-2">
                      <div className="space-y-1.5">
                        <div
                          className={`font-mono text-[10px] uppercase tracking-[0.16em] font-bold ${
                            isFeatured ? "text-[#C7A96F]" : "text-[#8A6832]"
                          }`}
                        >
                          {plan.roleLabel}
                        </div>
                        <h3
                          className={`font-abhaya text-3xl font-bold leading-tight ${
                            isFeatured ? "text-[#FAF8F4]" : "text-[#090909]"
                          }`}
                        >
                          {plan.name}
                        </h3>
                        <p
                          className={`text-xs leading-relaxed ${
                            isFeatured ? "text-[#FAF8F4]/78" : "text-[#56463A]"
                          }`}
                        >
                          {plan.tagline}
                        </p>
                      </div>

                      <div className="pt-4 border-t border-current/12">
                        <div className="flex items-baseline gap-1.5">
                          <span className="font-mono text-xs opacity-75">R$</span>
                          <span className="font-mono text-4xl sm:text-5xl font-bold tracking-tight">
                            {displayPrice.toLocaleString("pt-BR")}
                          </span>
                          <span className="text-xs font-semibold opacity-80">
                            {billingCycle === "annual" ? "/ano" : "/mês"}
                          </span>
                        </div>
                        <p className="font-mono text-[11px] opacity-80 mt-1.5">
                          {billingCycle === "monthly"
                            ? `${plan.dailyEquivalent} · ou R$ ${plan.annualTotal.toLocaleString(
                                "pt-BR"
                              )}/ano (2 meses grátis)`
                            : `Equivale a R$ ${plan.annualMonthly
                                .toFixed(2)
                                .replace(".", ",")}/mês · economia de 2 mensalidades`}
                        </p>
                      </div>

                      <ul className="space-y-2.5 text-xs leading-relaxed">
                        {plan.items.map((item) => (
                          <li key={item} className="flex items-start gap-2.5">
                            <Check
                              className={`w-4 h-4 shrink-0 mt-0.5 ${
                                isFeatured ? "text-[#C7A96F]" : "text-[#8A6832]"
                              }`}
                            />
                            <span className={isFeatured ? "text-[#FAF8F4]/92" : "text-[#3E2B1E]"}>
                              {item}
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div className="space-y-2.5 pt-2">
                      {directUrl ? (
                        <>
                          <a
                            href={directUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`w-full py-4 px-5 rounded-full text-xs font-bold inline-flex items-center justify-center gap-2 transition-all shadow-md ${
                              isFeatured
                                ? "bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909]"
                                : "bg-[#111113] hover:bg-[#261810] text-[#FAF8F4]"
                            }`}
                          >
                            {plan.cta} · Pix ou Cartão
                            <ArrowRight className="w-3.5 h-3.5" />
                          </a>
                          <Link
                            href={trialHref}
                            className={`block text-center text-[11px] underline underline-offset-2 transition-opacity hover:opacity-100 ${
                              isFeatured ? "text-[#FAF8F4]/78" : "text-[#56463A]"
                            }`}
                          >
                            ou iniciar 7 dias gratuitos sem cartão
                          </Link>
                        </>
                      ) : (
                        <>
                          <Link
                            href={trialHref}
                            className={`w-full py-4 px-5 rounded-full text-xs font-bold inline-flex items-center justify-center gap-2 transition-all shadow-md ${
                              isFeatured
                                ? "bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909]"
                                : "bg-[#111113] hover:bg-[#261810] text-[#FAF8F4]"
                            }`}
                          >
                            {plan.cta} · 7 dias sem cartão
                            <ArrowRight className="w-3.5 h-3.5" />
                          </Link>
                          <p
                            className={`text-center font-mono text-[10px] ${
                              isFeatured ? "text-[#FAF8F4]/65" : "text-[#6E5D4F]"
                            }`}
                          >
                            Sem cartão no teste · 15 dias de garantia na assinatura
                          </p>
                        </>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Bloco Dedicado High-Ticket: Consultoria Estratégica Avulsa (R$ 1.000 Pagamento Único) */}
            <div className="rounded-3xl bg-[#FFFFFF] border-2 border-[#3E2B1E]/18 p-7 sm:p-10 shadow-md grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
              <div className="lg:col-span-7 space-y-4">
                <span className="inline-block px-3.5 py-1 rounded-full bg-[#C7A96F]/18 border border-[#8A6832]/35 font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
                  {CONSULTING_PLAN.badge}
                </span>
                <h3 className="font-abhaya text-3xl sm:text-4xl font-bold text-[#090909] leading-tight">
                  {CONSULTING_PLAN.name} —{" "}
                  <span className="text-[#8A6832]">
                    nossa mesa sênior estruturando sua marca.
                  </span>
                </h3>
                <p className="text-sm text-[#56463A] leading-relaxed">
                  {CONSULTING_PLAN.tagline}
                </p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-2">
                  {CONSULTING_PLAN.deliverables.map((item) => (
                    <div
                      key={item}
                      className="flex items-start gap-2 text-xs text-[#261810] leading-relaxed"
                    >
                      <CheckCircle2 className="w-4 h-4 text-[#8A6832] shrink-0 mt-0.5" />
                      <span>{item}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="lg:col-span-5 p-6 sm:p-7 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 space-y-5 text-center lg:text-left">
                <div className="space-y-1">
                  <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#6E5D4F] font-bold">
                    INVESTIMENTO ÚNICO · SEM RECORRÊNCIA
                  </div>
                  <div className="flex items-baseline justify-center lg:justify-start gap-1.5">
                    <span className="font-mono text-sm text-[#56463A]">R$</span>
                    <span className="font-mono text-5xl font-bold text-[#090909] tracking-tight">
                      {CONSULTING_PLAN.price.toLocaleString("pt-BR")}
                    </span>
                    <span className="text-xs font-semibold text-[#6E5D4F]">à vista ou cartão</span>
                  </div>
                  <p className="text-[11px] text-[#56463A]">
                    Escopo fechado com 4 Estudos em PDF curados, apresentação em slides e reunião
                    individual.
                  </p>
                </div>

                {consultingDirectUrl ? (
                  <a
                    href={consultingDirectUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full py-4 px-6 rounded-full bg-[#111113] hover:bg-[#261810] text-[#FAF8F4] text-xs font-bold inline-flex items-center justify-center gap-2 shadow-md transition-all"
                  >
                    {CONSULTING_PLAN.cta}
                    <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
                  </a>
                ) : (
                  <Link
                    href="/trial?plan=consultoria_avulsa&cycle=annual"
                    className="w-full py-4 px-6 rounded-full bg-[#111113] hover:bg-[#261810] text-[#FAF8F4] text-xs font-bold inline-flex items-center justify-center gap-2 shadow-md transition-all"
                  >
                    {CONSULTING_PLAN.cta}
                    <ArrowRight className="w-4 h-4 text-[#C7A96F]" />
                  </Link>
                )}
              </div>
            </div>

            {/* Faixa Institucional de Garantias & Governança */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <ShieldCheck className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">
                    Fontes públicas verificáveis
                  </h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Toda informação do Estudo de Público e cada alerta do Radar trazem URL pública
                    para auditoria direta.
                  </p>
                </div>
              </div>
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <Lock className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">
                    Isolamento multi-tenant, LGPD & 2FA
                  </h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Seus estudos de Público, Posicionamento e Linha Editorial ficam isolados na sua
                    conta com proteção em duas etapas.
                  </p>
                </div>
              </div>
              <div className="p-5 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 flex items-start gap-3.5">
                <Sliders className="w-5 h-5 text-[#8A6832] shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-bold text-[#090909]">
                    7 dias livres + 15 dias de garantia
                  </h4>
                  <p className="text-xs text-[#56463A] mt-1 leading-relaxed">
                    Cancelamento em cliques, sem fidelidade oculta e com{" "}
                    <Link href="/seguranca" className="text-[#8A6832] font-semibold underline">
                      governança de dados transparente
                    </Link>
                    .
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================================
            9.5. FAQ — PERGUNTAS E RESPOSTAS FREQUENTES
            =================================================================== */}
        <section id="faq" className="scroll-mt-24 py-16 sm:py-24 border-b border-[#3E2B1E]/12">
          <div className="mz-shell max-w-4xl mx-auto space-y-10">
            <div className="text-center space-y-3">
              <span className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                ESCLARECIMENTOS FINAIS · SEM LETRAS MIÚDAS
              </span>
              <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#090909] leading-tight">
                Perguntas frequentes antes de começar.
              </h2>
            </div>

            <div className="space-y-3">
              {FAQ_ITEMS.map((item, idx) => {
                const isOpen = openFaqIndex === idx;
                return (
                  <div
                    key={item.q}
                    className="rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/14 overflow-hidden transition-colors"
                  >
                    <button
                      type="button"
                      onClick={() => setOpenFaqIndex(isOpen ? null : idx)}
                      className="w-full px-6 py-5 text-left flex items-center justify-between gap-4 cursor-pointer hover:bg-[#FAF8F4]/70 transition-colors"
                    >
                      <span className="font-abhaya text-xl sm:text-2xl font-bold text-[#090909] leading-snug">
                        {item.q}
                      </span>
                      <ChevronDown
                        className={`w-5 h-5 text-[#8A6832] shrink-0 transition-transform duration-300 ${
                          isOpen ? "rotate-180" : ""
                        }`}
                      />
                    </button>
                    <AnimatePresence initial={false}>
                      {isOpen && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: "auto" }}
                          exit={{ opacity: 0, height: 0 }}
                          transition={{ duration: 0.25, ease: "easeInOut" }}
                          className="overflow-hidden"
                        >
                          <div className="px-6 pb-5 pt-1 text-xs sm:text-sm text-[#56463A] leading-relaxed border-t border-[#3E2B1E]/8">
                            {item.a}
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* ===================================================================
            10. FECHAMENTO BINÁRIO + P.S. / P.P.S. DO FIO DOURADO
            =================================================================== */}
        <section className="py-16 sm:py-24 bg-[#111113] text-[#FAF8F4]">
          <div className="max-w-4xl mx-auto px-5 sm:px-8 space-y-10">
            <div className="text-center space-y-5">
              <span className="font-mono text-[11px] uppercase tracking-[0.2em] text-[#C7A96F] font-bold">
                A DECISÃO É BINÁRIA
              </span>
              <h2 className="font-abhaya text-3xl sm:text-5xl font-bold text-[#FAF8F4] leading-tight">
                Você pode fechar esta aba e voltar para o achismo na segunda-feira — ou assumir o
                controle da narrativa do seu mercado hoje.
              </h2>
              <p className="text-sm sm:text-base text-[#FAF8F4]/78 max-w-2xl mx-auto leading-relaxed">
                O seu mercado não vai desacelerar esperando você descobrir sozinho o que o seu
                comprador quer ouvir. Coloque o Marco Zero à prova no seu segmento agora.
              </p>

              <div className="pt-3 flex flex-col sm:flex-row items-center justify-center gap-3.5">
                <a
                  href="#raio-x-live"
                  className="w-full sm:w-auto px-8 py-4 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-sm font-bold inline-flex items-center justify-center gap-2 transition-all shadow-lg"
                >
                  Rodar meu Raio-X Grátis agora
                  <ArrowRight className="w-4 h-4" />
                </a>
                <Link
                  href="/trial?plan=growth&cycle=monthly"
                  className="w-full sm:w-auto px-7 py-4 rounded-full bg-[#1C1C20] hover:bg-[#2A2A30] text-[#FAF8F4] border border-[#C7A96F]/45 text-sm font-semibold inline-flex items-center justify-center gap-2 transition-all"
                >
                  Iniciar 7 dias completos sem cartão
                </Link>
              </div>
            </div>

            {/* P.S. & P.P.S. — O Fio Dourado da Carta #7 */}
            <div className="rounded-3xl bg-[#18181C] border border-[#C7A96F]/30 p-6 sm:p-8 space-y-4 text-xs sm:text-sm text-[#FAF8F4]/85 leading-relaxed">
              <p>
                <strong className="text-[#C7A96F] font-mono uppercase tracking-wider mr-1.5">
                  P.S.
                </strong>
                O <strong className="text-[#FAF8F4]">Raio-X de Mercado</strong> leva menos de um
                minuto e entrega seu estudo completo em PDF na tela e no seu e-mail, por nossa conta.
                O único risco real desta página não é testar o Marco Zero — é sair dela sem sequer
                enxergar o ponto cego que os seus concorrentes estão deixando aberto hoje.
              </p>
            </div>
          </div>
        </section>
      </main>

      {/* =====================================================================
          RODAPÉ INSTITUCIONAL
          ===================================================================== */}
      <footer className="relative z-10 border-t border-[#3E2B1E]/12 bg-[#F3EFE6] pb-24 lg:pb-0">
        <div className="mz-shell py-10 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-[#6E5D4F]">
          <div className="flex items-center gap-2.5">
            <MarcoZeroMark className="w-4 h-4" />
            <span className="font-abhaya text-lg font-bold text-[#261810]">marco zero.</span>
            <span className="opacity-60">© 2026</span>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-5">
            <Link href="/raio-x" className="hover:text-[#261810] transition-colors">
              Raio-X de Mercado
            </Link>
            <Link href="/termos" className="hover:text-[#261810] transition-colors">
              Termos e Políticas
            </Link>
            <Link href="/seguranca" className="hover:text-[#261810] transition-colors">
              Segurança e LGPD
            </Link>
            <Link href="/changelog" className="hover:text-[#261810] transition-colors">
              Atualizações
            </Link>
            <Link href="/login" className="hover:text-[#261810] font-semibold transition-colors">
              Acessar plataforma
            </Link>
          </div>
        </div>
      </footer>

      {/* =====================================================================
          MODAL META-PROVA: "AUTÓPSIA DESTA CARTA" (CARTA Nº 7 · THE ECONOMIST)
          ===================================================================== */}
      {showPageXRay && (
        <div
          className="fixed inset-0 z-50 bg-[#090909]/75 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setShowPageXRay(false)}
        >
          <div
            className="max-w-3xl w-full max-h-[90vh] overflow-y-auto rounded-3xl bg-[#FAF8F4] border border-[#C7A96F]/60 shadow-2xl p-6 sm:p-8 space-y-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4 border-b border-[#3E2B1E]/12 pb-4">
              <div>
                <div className="font-mono text-[10px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
                  META-PROVA DO SWIPE FILE · CARTA ELEITA PARA ESTA CAMPANHA
                </div>
                <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909] mt-1">
                  Autópsia desta Página · Carta nº 7 (The Economist)
                </h3>
                <p className="text-xs text-[#56463A] mt-1">
                  Referência principal: <strong>The Economist — Letter #7 (M. M. Scardino)</strong>,
                  combinada com Fact Stacking de <strong>Rolls-Royce #43 (David Ogilvy)</strong>,
                  Velvet Cord de <strong>American Express #17</strong> e Fascinações de{" "}
                  <strong>Bottom Line Personal #6</strong>.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowPageXRay(false)}
                className="p-2 rounded-full hover:bg-[#3E2B1E]/8 text-[#6E5D4F] cursor-pointer shrink-0"
                aria-label="Fechar modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {AUTOPSY_STAGES.map((stage) => (
                <div
                  key={stage.step}
                  className="p-4 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5"
                >
                  <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-[#8A6832]">
                    {stage.step}
                  </div>
                  <p className="text-[11px] text-[#6E5D4F] leading-relaxed">
                    <strong className="text-[#261810]">No original:</strong> {stage.original}
                  </p>
                  <p className="text-[11px] text-[#261810] leading-relaxed">
                    <strong className="text-[#8A6832]">Aqui:</strong> {stage.applied}
                  </p>
                </div>
              ))}
            </div>

            <div className="space-y-2">
              <div className="font-mono text-[10px] uppercase tracking-wider text-[#8A6832] font-bold">
                MOLDE 50/50 DESTA CARTA PRONTO PARA ADAPTAR AO SEU NEGÓCIO:
              </div>
              <pre className="p-4 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/35 text-xs whitespace-pre-wrap font-mono leading-relaxed max-h-[240px] overflow-y-auto">
                {ECONOMIST_50_50_TEMPLATE}
              </pre>
            </div>

            <div className="pt-1 flex flex-wrap items-center justify-between gap-3">
              <button
                type="button"
                onClick={handleCopyPageModel}
                className="px-5 py-3 rounded-full bg-[#111113] hover:bg-[#261810] text-[#C7A96F] text-xs font-bold inline-flex items-center gap-2 cursor-pointer transition-all"
              >
                {copiedPageModel ? (
                  <>
                    <Check className="w-4 h-4 text-emerald-400" />
                    Molde da Carta nº 7 Copiado!
                  </>
                ) : (
                  <>
                    <Copy className="w-4 h-4" />
                    Copiar Molde 50/50 da Carta nº 7
                  </>
                )}
              </button>

              <a
                href="#raio-x-live"
                onClick={() => setShowPageXRay(false)}
                className="px-5 py-3 rounded-full bg-[#C7A96F] hover:bg-[#D5BA84] text-[#090909] text-xs font-bold inline-flex items-center gap-1.5 transition-all"
              >
                Rodar meu Raio-X de Mercado grátis
                <ArrowRight className="w-3.5 h-3.5" />
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
