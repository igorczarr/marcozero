"use client";

import React, { useState } from "react";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";
import {
  BookOpen,
  Check,
  CheckCircle2,
  Copy,
  Film,
  Layers,
  Radar,
  Award,
  Sliders,
  UserSearch,
} from "lucide-react";

type CaseId = "nutricionista" | "medico" | "consultor" | "arquitetura";

interface ScriptBlock {
  tag: string;
  templateWithMarkers: string;
  personalizedText: string;
  alteredPoints: string[];
}

interface SwipeCaseStudy {
  id: CaseId;
  tabLabel: string;
  marketLabel: string;
  contentStyle: string;
  swipeLetterNumber: string;
  swipeLetterTitle: string;
  swipePrinciple: string;
  voiceTone: string;
  uniqueMechanism: string;
  headline: string;
  objective: string;
  blocks: ScriptBlock[];
  personaSource: string;
  personaQuote: string;
  radarSignal: string;
}

const SWIPE_CASE_STUDIES: Record<CaseId, SwipeCaseStudy> = {
  nutricionista: {
    id: "nutricionista",
    tabLabel: "Nutricionista · Carta nº 01",
    marketLabel: "Nutrição Clínica & Emagrecimento",
    contentStyle: "Roteiro de Reel · Quebra de Mito",
    swipeLetterNumber: "Carta Clássica nº 01 do Swipe File",
    swipeLetterTitle: "A Bifurcação de Destinos (Martin Conroy, 1974)",
    swipePrinciple:
      "Abre com duas pessoas idênticas em esforço que colhem resultados opostos — forçando o cérebro a buscar a variável oculta.",
    voiceTone: "Científico, direto e acolhedor",
    uniqueMechanism: "Ajuste de Resposta Inflamatória & Ordem dos Macronutrientes",
    headline: "Por que duas pessoas igualmente disciplinadas têm dificuldade para emagrecer",
    objective:
      "Desmontar a culpa de quem faz dieta restritiva e posicionar a avaliação metabólica do consultório",
    blocks: [
      {
        tag: "00:00 – 00:04 · ABERTURA (CONTRASTE DIRETO)",
        templateWithMarkers:
          "“Temos lado a lado [DOIS PERFIS DO SEU NICHO IGUALMENTE DEDICADOS]. Um já conquistou [META CONCRETA]. O outro ainda depende de [SACRIFÍCIO FRUSTRANTE DO PÚBLICO]. O que separou os dois?”",
        personalizedText:
          "“Temos lado a lado duas pessoas igualmente disciplinadas. Uma já eliminou 10kg. A outra ainda depende de dietas restritivas. O que separou as duas?”",
        alteredPoints: [
          "duas pessoas igualmente disciplinadas",
          "já eliminou 10kg",
          "ainda depende de dietas restritivas",
        ],
      },
      {
        tag: "00:04 – 00:20 · POR QUE AS SOLUÇÕES COMUNS FALHAM",
        templateWithMarkers:
          "“Não é [MITO COMUM 1], nem [ESFORÇO EM DOBRO 2], tampouco [ATALHO DA MODA 3]. [O CORPO / O MERCADO] não reage a quem trabalha dobrado — reage a quem reproduz [PRINCÍPIO CENTRAL DO SEU MÉTODO].”",
        personalizedText:
          "“Não é metabolismo acelerado, nem o treino em dobro, tampouco fármacos. O corpo não reage a quem trabalha dobrado — reage a quem consegue reproduzir o esforço certo para o próprio corpo.”",
        alteredPoints: [
          "metabolismo acelerado",
          "o treino em dobro",
          "fármacos",
          "o esforço certo para o próprio corpo",
        ],
      },
      {
        tag: "00:20 – 00:42 · SEU MECANISMO + CASO PRÁTICO",
        templateWithMarkers:
          "“Quando você para de [ERRO QUE SUA PERSONA COMETE] e ajusta [SEU MECANISMO ÚNICO], [SINTOMA MAIS DOLOROSO] desaparece e o resultado destrava.”",
        personalizedText:
          "“Quando você para de cortar calorias às cegas e ajusta a resposta inflamatória e a janela de saciedade que mapeamos no exame, a fome noturna desaparece e o peso destrava.”",
        alteredPoints: [
          "cortar calorias às cegas",
          "a resposta inflamatória e a janela de saciedade",
          "a fome noturna",
        ],
      },
      {
        tag: "00:42 – 00:55 · CHAMADA PARA CONVERSA",
        templateWithMarkers:
          "“Comente [PALAVRA-CHAVE DO SEU NICHO] aqui embaixo que eu te envio no Direct [DIAGNÓSTICO / PROTOCOLO PRÁTICO DA SUA CONSULTA].”",
        personalizedText:
          "“Comente METABOLISMO aqui embaixo que eu te envio no Direct os 3 marcadores que avalio na primeira consulta para destravar a perda de gordura.”",
        alteredPoints: ["METABOLISMO", "os 3 marcadores que avalio na primeira consulta"],
      },
    ],
    personaSource: "Comentários reais minerados no YouTube BR + Reclame Aqui + Google SEO",
    personaQuote:
      "“Faço dieta de segunda a sábado, treino 5x na semana, passo fome à noite e a balança não desce 100 gramas.”",
    radarSignal:
      "Alta de +180% nas buscas por “efeito platô emagrecimento” e rejeição crescente a dietas hipocalóricas genéricas.",
  },
  medico: {
    id: "medico",
    tabLabel: "Médico · Carta nº 14",
    marketLabel: "Medicina Integrativa & Longevidade",
    contentStyle: "Carrossel / Vídeo de Autoridade · Mecanismo Oculto",
    swipeLetterNumber: "Carta Clássica nº 14 do Swipe File",
    swipeLetterTitle: "A Análise do Sintoma Ignorado (Eugene Schwartz, 1966)",
    swipePrinciple:
      "Valida a frustração de quem já ouviu que 'está tudo normal' e revela a causa invisível que os exames superficiais não olham.",
    voiceTone: "Clínico, cirúrgico e de alta confiança",
    uniqueMechanism: "Investigação de Conversão Periférica & Ritmo Mitocondrial",
    headline: "Por que exames de sangue 'normais' escondem a causa real da sua exaustão às 15h",
    objective:
      "Atrair pacientes de alto ticket frustrados com consultas rápidas de convênio",
    blocks: [
      {
        tag: "BLOCO 1 · O PARADOXO DO DIAGNÓSTICO SUPERFICIAL",
        templateWithMarkers:
          "“Você recebe [AVALIAÇÃO PADRÃO DO SEU SETOR], ouve que está tudo 'dentro do normal', mas continua sofrendo com [SINTOMA DIÁRIO QUE A PERSONA RELATA]. Onde está a falha?”",
        personalizedText:
          "“Você recebe o hemograma padrão, ouve que está tudo 'dentro do normal', mas continua travando de exaustão e névoa mental todo dia às 15h. Onde está a falha?”",
        alteredPoints: [
          "o hemograma padrão",
          "travando de exaustão e névoa mental todo dia às 15h",
        ],
      },
      {
        tag: "BLOCO 2 · POR QUE A ABORDAGEM COMUM FALHA",
        templateWithMarkers:
          "“O erro não está em você — está em medir apenas [MÉTRICA RASA DO MERCADO]. Valores de referência estatísticos foram criados para detectar [EXTREMO], não para medir [ALTA PERFORMANCE DO SEU CLIENTE].”",
        personalizedText:
          "“O erro não está em você — está em olhar apenas o TSH isolado em uma consulta de 10 minutos. Faixas laboratoriais comuns foram criadas para detectar doença instalada, não vitalidade celular.”",
        alteredPoints: [
          "o TSH isolado em uma consulta de 10 minutos",
          "doença instalada",
          "vitalidade celular",
        ],
      },
      {
        tag: "BLOCO 3 · A REVELAÇÃO DO SEU MECANISMO",
        templateWithMarkers:
          "“Quando cruzamos [MARCADOR PROFUNDO 1 DO SEU MÉTODO] com [MARCADOR PROFUNDO 2], enxergamos o bloqueio exato e devolvemos [TRANSFORMAÇÃO TANGÍVEL].”",
        personalizedText:
          "“Quando cruzamos a conversão de T3 livre intracelular com a reserva de ferritina e a curva de cortisol salivar, enxergamos o bloqueio bioquímico e devolvemos o foco que você tinha aos 28 anos.”",
        alteredPoints: [
          "a conversão de T3 livre intracelular",
          "a reserva de ferritina e a curva de cortisol salivar",
          "o foco que você tinha aos 28 anos",
        ],
      },
      {
        tag: "BLOCO 4 · CONVITE PARA TRIAGEM QUALIFICADA",
        templateWithMarkers:
          "“Comente [PALAVRA-CHAVE CLÍNICA] para receber no Direct [GUIA / ROTEIRO DE PREPARAÇÃO PARA CONSULTA].”",
        personalizedText:
          "“Comente EXAMES aqui embaixo que minha equipe te envia no Direct a relação dos 8 marcadores metabólicos que investigamos na consulta médica aprofundada.”",
        alteredPoints: [
          "EXAMES",
          "a relação dos 8 marcadores metabólicos que investigamos",
        ],
      },
    ],
    personaSource: "YouTube Saúde Executiva + Avaliações Amazon + Fóruns de Pacientes",
    personaQuote:
      "“Já passei por três médicos este ano, todos dizem que meus exames estão ótimos, mas eu acordo mais cansado do que fui dormir.”",
    radarSignal:
      "Artigos Europe PMC (DOI) sobre fadiga subclínica + pico de buscas por medicina de longevidade e check-up executivo.",
  },
  consultor: {
    id: "consultor",
    tabLabel: "Consultor / B2B · Carta nº 27",
    marketLabel: "Consultoria Empresarial, Finanças & Direito B2B",
    contentStyle: "Vídeo Executivo / LinkedIn & Reels · Auditoria de Lucro",
    swipeLetterNumber: "Carta Clássica nº 27 do Swipe File",
    swipeLetterTitle: "O Vazamento Silencioso de Caixa (Gary Bencivenga / Boardroom)",
    swipePrinciple:
      "Mostra ao empresário que o perigo real não está onde ele olha todo dia (vendas brutas), mas no ralo invisível que corrói o lucro líquido.",
    voiceTone: "Executivo, analítico e provocativo",
    uniqueMechanism: "Auditoria de Margem de Contribuição por Contrato",
    headline: "O erro silencioso nos contratos que drena 40% do lucro de empresas que faturam bem",
    objective:
      "Fazer donos de empresas que faturam acima de R$ 200 mil/mês pedirem diagnóstico privado",
    blocks: [
      {
        tag: "BLOCO 1 · O PROBLEMA REAL DO EMPRESÁRIO",
        templateWithMarkers:
          "“Sua operação bateu recorde de [INDICADOR DE VAIDADE DO SETOR], a equipe está no limite, mas quando você fecha o mês, [FRUSTRAÇÃO FINANCEIRA REAL DA PERSONA].”",
        personalizedText:
          "“Sua empresa bateu recorde de faturamento bruto neste trimestre, a operação está no limite, mas quando você olha o caixa livre no dia 30, parece que trabalhou apenas para pagar folha e imposto.”",
        alteredPoints: [
          "faturamento bruto neste trimestre",
          "olha o caixa livre no dia 30",
          "pagar folha e imposto",
        ],
      },
      {
        tag: "BLOCO 2 · ONDE O DINHEIRO REALMENTE VAZA",
        templateWithMarkers:
          "“9 em cada 10 empresários tentam resolver isso com [SOLUÇÃO ERRADA PADRÃO]. Mas vender mais de um produto com [FALHA ESTRUTURAL QUE VOCÊ CORRIGE] só acelera o prejuízo.”",
        personalizedText:
          "“9 em cada 10 fundadores tentam resolver isso contratando mais vendedores. Mas escalar vendas em contratos com escopo aberto e margem mal precificada só multiplica o vazamento.”",
        alteredPoints: [
          "contratando mais vendedores",
          "contratos com escopo aberto e margem mal precificada",
        ],
      },
      {
        tag: "BLOCO 3 · A INTERVENÇÃO DO SEU MÉTODO",
        templateWithMarkers:
          "“Quando aplicamos [SEU PROTOCOLO DE AUDITORIA] e isolamos os 20% de [ORIGEM DO DESPERDÍCIO], você recupera caixa imediato sem [ESFORÇO QUE O CLIENTE QUER EVITAR].”",
        personalizedText:
          "“Quando aplicamos a Matriz de Rentabilidade por Cliente e renegociamos os 20% de contratos que consomem 75% das horas da sua equipe, o lucro líquido dobra sem aumentar um real em mídia.”",
        alteredPoints: [
          "a Matriz de Rentabilidade por Cliente",
          "contratos que consomem 75% das horas da sua equipe",
          "o lucro líquido dobra sem aumentar um real em mídia",
        ],
      },
      {
        tag: "BLOCO 4 · CHAMADA EXECUTIVA",
        templateWithMarkers:
          "“Comente [PALAVRA-CHAVE B2B] que envio no Direct [FERRAMENTA / DIAGNÓSTICO EXECUTIVO].”",
        personalizedText:
          "“Comente MARGEM aqui embaixo que eu te envio no Direct a planilha de raio-x de rentabilidade por contrato que usamos nas empresas assessoradas.”",
        alteredPoints: [
          "MARGEM",
          "a planilha de raio-x de rentabilidade por contrato",
        ],
      },
    ],
    personaSource: "Reddit Negócios BR + Comentários YouTube Gestão + Buscas B2B",
    personaQuote:
      "“Faturamos R$ 350 mil por mês, todo mundo acha que estou rico, mas vivo pagando juros de capital de giro.”",
    radarSignal:
      "Tendência Google Trends BR: alta histórica em buscas por reestruturação financeira, tributária e eficiência de margem.",
  },
  arquitetura: {
    id: "arquitetura",
    tabLabel: "Estética & Alto Padrão · Carta nº 42",
    marketLabel: "Arquitetura, Odontologia Estética & Marcas Premium",
    contentStyle: "Reel / Carrossel de Desejo & Contraste Sensorial",
    swipeLetterNumber: "Carta Clássica nº 42 do Swipe File",
    swipeLetterTitle: "A Prova Tangível de Precisão (Claude Hopkins / Scientific Advertising)",
    swipePrinciple:
      "Substitui adjetivos vagos ('qualidade', 'exclusivo') por um detalhe técnico visível a olho nu que separa o trabalho artesanal da cópia barata.",
    voiceTone: "Sofisticado, visual e autoral",
    uniqueMechanism: "Proporção Áurea & Naturalidade Imperceptível",
    headline: "O detalhe de 2 milímetros que denuncia quando um procedimento estético foi padronizado",
    objective:
      "Posicionar valor premium e eliminar comparação de preço com clínicas de volume",
    blocks: [
      {
        tag: "BLOCO 1 · O MEDO SECRETO DO CLIENTE PREMIUM",
        templateWithMarkers:
          "“O maior medo de quem busca [SEU SERVIÇO DE ALTO PADRÃO] não é investir — é pagar caro e sair com [RESULTADO ARTIFICIAL QUE A PERSONA REJEITA].”",
        personalizedText:
          "“O maior medo de quem decide transformar o sorriso com lentes de porcelana não é o investimento — é entrar em uma sala e todo mundo perceber na hora que os dentes são artificiais.”",
        alteredPoints: [
          "transformar o sorriso com lentes de porcelana",
          "todo mundo perceber na hora que os dentes são artificiais",
        ],
      },
      {
        tag: "BLOCO 2 · O DETALHE TÉCNICO QUE NINGUÉM CONTA",
        templateWithMarkers:
          "“O aspecto artificial acontece quando o profissional ignora [DETALHE TÉCNICO DO SEU OFÍCIO] e aplica o mesmo molde em rostos ou projetos diferentes.”",
        personalizedText:
          "“Esse aspecto de 'teclado de piano' acontece quando a clínica ignora a microtextura translúcida da borda incisal e cola o mesmo branco opaco padronizado em qualquer formato de rosto.”",
        alteredPoints: [
          "a microtextura translúcida da borda incisal",
          "o mesmo branco opaco padronizado em qualquer formato de rosto",
        ],
      },
      {
        tag: "BLOCO 3 · A ASSINATURA DO SEU TRABALHO",
        templateWithMarkers:
          "“No nosso protocolo de [NOME DA SUA TÉCNICA], desenhamos [ELEMENTO PERSONALIZADO] para que as pessoas elogiem [EFEITO DESEJADO], sem nunca adivinhar o que você fez.”",
        personalizedText:
          "“No nosso protocolo de Visagismo Cerâmico Artesanal, esculpimos a passagem de luz camada por camada para que as pessoas digam 'como você rejuvenesceu', sem saber apontar o porquê.”",
        alteredPoints: [
          "Visagismo Cerâmico Artesanal",
          "esculpimos a passagem de luz camada por camada",
          "'como você rejuvenesceu'",
        ],
      },
      {
        tag: "BLOCO 4 · CONVITE PARA AVALIAÇÃO",
        templateWithMarkers:
          "“Comente [PALAVRA-CHAVE PREMIUM] para receber no Direct [ESTUDO DE CASOS / DOSSIÊ VISUAL].”",
        personalizedText:
          "“Comente NATURAL aqui embaixo que eu te envio no Direct 4 estudos de caso mostrando a diferença entre a porcelana industrial e a escultura translúcida.”",
        alteredPoints: [
          "NATURAL",
          "4 estudos de caso mostrando a diferença entre a porcelana industrial e a escultura translúcida",
        ],
      },
    ],
    personaSource: "Comentários Instagram/YouTube Estética + Reclame Aqui + Buscas Visuais",
    personaQuote:
      "“Quero melhorar minha imagem, mas tenho pavor de ficar com aquela aparência exagerada e artificial que vejo por aí.”",
    radarSignal:
      "Movimento global 'Quiet Luxury' & Naturalidade: queda de 60% na procura por procedimentos padronizados e alta em estética invisível.",
  },
};

function highlightAlteredSegments(text: string, segments: string[]) {
  if (!segments.length) return text;
  const escaped = segments
    .filter(Boolean)
    .sort((a, b) => b.length - a.length)
    .map((s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  if (!escaped.length) return text;

  const regex = new RegExp(`(${escaped.join("|")})`, "g");
  const parts = text.split(regex);

  return parts.map((part, i) => {
    const isMatch = segments.some((s) => s === part);
    if (isMatch) {
      return (
        <mark
          key={i}
          className="px-1.5 py-0.5 mx-0.5 rounded-md bg-[#C7A96F]/28 text-[#261810] font-semibold border-b-2 border-[#8A6832]"
          title="Ponto moldado com os dados do seu negócio (Público + Posicionamento + Nicho)"
        >
          {part}
        </mark>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

export function XRayDemoCard() {
  const [activeCaseId, setActiveCaseId] = useState<CaseId>("nutricionista");
  const [viewMode, setViewMode] = useState<"personalizado" | "template_marcado">("personalizado");
  const [copied, setCopied] = useState(false);

  const study = SWIPE_CASE_STUDIES[activeCaseId];

  const handleCopy = () => {
    const text = study.blocks
      .map(
        (b) =>
          `${b.tag}\n[TEMPLATE]: ${b.templateWithMarkers}\n[PEÇA PERSONALIZADA]: ${b.personalizedText}`
      )
      .join("\n\n");
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/15 shadow-[0_32px_80px_-28px_rgba(10,10,12,0.16)] overflow-hidden">
      {/* Topo: Escolha de Mercado + Modelo Diferente para cada Nicho */}
      <div className="px-5 sm:px-7 py-5 border-b border-[#3E2B1E]/12 bg-[#111113] text-[#FAF8F4] flex flex-col xl:flex-row xl:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F] font-bold">
            {SWIPE_VERIFIED_FLOOR}+ MODELOS NO SWIPE FILE · MOLDAGEM PARA CADA OBJETIVO
          </div>
          <p className="text-xs text-[#FAF8F4]/80">
            Alterne entre as áreas abaixo: veja como usamos{" "}
            <strong className="text-[#FAF8F4]">estruturas diferentes do Swipe File</strong> para cada objetivo
            de conteúdo e indicamos exatamente onde você faz a moldagem para o seu negócio:
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          {(Object.values(SWIPE_CASE_STUDIES) as SwipeCaseStudy[]).map((item) => {
            const active = item.id === activeCaseId;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setActiveCaseId(item.id)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer border ${
                  active
                    ? "bg-[#C7A96F] text-[#090909] border-[#C7A96F] shadow-sm"
                    : "bg-[#1C1C20] text-[#FAF8F4]/85 border-[#FAF8F4]/12 hover:border-[#C7A96F]/50"
                }`}
              >
                {item.tabLabel}
              </button>
            );
          })}
        </div>
      </div>

      {/* Barra de Alternância: Ver Peça com Pontos Marcados vs Ver Modelo com Lacunas */}
      <div className="px-5 sm:px-7 py-3.5 border-b border-[#3E2B1E]/10 bg-[#FAF8F4] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-xs text-[#56463A]">
          <Sliders className="w-4 h-4 text-[#8A6832] shrink-0" />
          <span>
            Os trechos <strong className="px-1.5 py-0.5 rounded bg-[#C7A96F]/28 text-[#261810] border-b-2 border-[#8A6832]">destacados em dourado</strong> são os{" "}
            <strong className="text-[#261810]">pontos de moldagem</strong> com os dados do seu público e do seu serviço:
          </span>
        </div>

        <div className="inline-flex items-center gap-1 p-1 rounded-full bg-[#F3EFE6] border border-[#3E2B1E]/15 shrink-0 self-start sm:self-auto">
          <button
            type="button"
            onClick={() => setViewMode("personalizado")}
            className={`px-3.5 py-1.5 rounded-full text-[11px] font-bold transition-all cursor-pointer ${
              viewMode === "personalizado"
                ? "bg-[#261810] text-[#FAF8F4]"
                : "text-[#6E5D4F] hover:text-[#261810]"
            }`}
          >
            Roteiro Moldado
          </button>
          <button
            type="button"
            onClick={() => setViewMode("template_marcado")}
            className={`px-3.5 py-1.5 rounded-full text-[11px] font-bold transition-all cursor-pointer ${
              viewMode === "template_marcado"
                ? "bg-[#261810] text-[#FAF8F4]"
                : "text-[#6E5D4F] hover:text-[#261810]"
            }`}
          >
            Ver Estrutura do Swipe File [LACUNAS]
          </button>
        </div>
      </div>

      {/* Corpo Split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-[#3E2B1E]/12">
        {/* ESQUERDA: O Roteiro com Marcação Visual dos Pontos de Personalização (2x2 em 1080p/2160p para não esticar) */}
        <div className="lg:col-span-7 2xl:col-span-8 p-6 sm:p-8 space-y-6 bg-[#FFFFFF]">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[#C7A96F]/18 text-[#8A6832] font-mono text-[11px] font-bold">
                <Award className="w-3.5 h-3.5" />
                {study.marketLabel}
              </span>
              <span className="px-2.5 py-1 rounded-md bg-[#FAF8F4] border border-[#3E2B1E]/12 font-mono text-[10px] text-[#56463A] font-semibold">
                {study.contentStyle}
              </span>
            </div>

            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#FAF8F4] hover:bg-[#F3EFE6] border border-[#3E2B1E]/15 font-mono text-[10px] font-bold text-[#261810] transition-colors cursor-pointer"
            >
              {copied ? (
                <>
                  <Check className="w-3 h-3 text-emerald-700" />
                  Modelo Copiado
                </>
              ) : (
                <>
                  <Copy className="w-3 h-3 text-[#8A6832]" />
                  Copiar Modelo + Exemplo
                </>
              )}
            </button>
          </div>

          <div>
            <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909] leading-tight">
              {study.headline}
            </h3>
            <p className="mt-1.5 text-xs sm:text-sm text-[#6E5D4F]">
              <strong className="text-[#261810]">Objetivo deste conteúdo:</strong> {study.objective}
            </p>
          </div>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
            {study.blocks.map((block, idx) => (
              <div
                key={idx}
                className="p-4 sm:p-5 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col justify-between space-y-3"
              >
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[#8A6832]">
                      {block.tag}
                    </span>
                    <span className="font-mono text-[10px] text-[#6E5D4F]">
                      {viewMode === "personalizado"
                        ? "Destacado = moldado para o seu negócio"
                        : "Colchetes = onde você molda"}
                    </span>
                  </div>

                  {viewMode === "personalizado" ? (
                    <p className="text-sm text-[#261810] leading-relaxed">
                      {highlightAlteredSegments(block.personalizedText, block.alteredPoints)}
                    </p>
                  ) : (
                    <p className="text-sm font-mono text-[#261810] leading-relaxed bg-[#FFFFFF] p-3.5 rounded-xl border border-[#8A6832]/40">
                      {block.templateWithMarkers}
                    </p>
                  )}
                </div>

                {viewMode === "personalizado" ? (
                  <div className="p-3 rounded-xl bg-[#FFFFFF] border border-dashed border-[#8A6832]/35 text-[11px] text-[#56463A] leading-relaxed">
                    <span className="font-mono text-[9px] uppercase tracking-wider text-[#8A6832] font-bold block mb-0.5">
                      Estrutura original deste bloco no Swipe File:
                    </span>
                    {block.templateWithMarkers}
                  </div>
                ) : (
                  <p className="text-xs text-[#56463A] leading-relaxed pt-2 border-t border-[#3E2B1E]/8">
                    <strong className="text-[#261810]">Como ficou moldado nesta área:</strong>{" "}
                    {block.personalizedText}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* DIREITA: O Modelo Utilizado + Dados do Negócio */}
        <div className="lg:col-span-5 2xl:col-span-4 p-6 sm:p-8 bg-[#FAF8F4] space-y-5">
          <div className="pb-3 border-b border-[#3E2B1E]/12">
            <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8A6832] font-bold">
              COMO FUNCIONA A MOLDAGEM COM O SWIPE FILE
            </div>
            <p className="text-xs text-[#6E5D4F] mt-0.5">
              Como escolhemos a estrutura certa do Swipe File e moldamos com os dados deste negócio
            </p>
          </div>

          {/* 1. O Modelo Específico da Biblioteca */}
          <div className="p-4 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
            <div className="flex items-center gap-2 text-[11px] font-mono font-bold uppercase tracking-wider text-[#8A6832]">
              <BookOpen className="w-3.5 h-3.5 text-[#8A6832]" />
              {study.swipeLetterNumber}
            </div>
            <p className="text-sm font-bold text-[#090909]">{study.swipeLetterTitle}</p>
            <p className="text-xs text-[#56463A] leading-relaxed">{study.swipePrinciple}</p>
          </div>

          {/* 2. Estudo de Público + Posicionamento */}
          <div className="p-4 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-2">
            <div className="flex items-center gap-2 text-[11px] font-mono font-bold uppercase tracking-wider text-[#261810]">
              <UserSearch className="w-3.5 h-3.5 text-[#8A6832]" />
              Estudo de Público e Posicionamento usado
            </div>
            <p className="text-[11px] font-semibold text-[#8A6832]">{study.personaSource}</p>
            <p className="text-xs text-[#56463A] italic leading-relaxed">{study.personaQuote}</p>
            <div className="pt-1 border-t border-[#3E2B1E]/8 text-[11px] text-[#261810] space-y-1">
              <div>
                <strong>Tom de voz aplicado:</strong> {study.voiceTone}
              </div>
              <div>
                <strong>Diferencial do serviço:</strong> {study.uniqueMechanism}
              </div>
            </div>
          </div>

          {/* 3. Timing & Mercado */}
          <div className="p-4 rounded-2xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-1.5">
            <div className="flex items-center gap-2 text-[11px] font-mono font-bold uppercase tracking-wider text-[#261810]">
              <Radar className="w-3.5 h-3.5 text-[#8A6832]" />
              Radar de Mercado deste Setor
            </div>
            <p className="text-xs text-[#56463A] leading-relaxed">{study.radarSignal}</p>
          </div>

          {/* 4. Orientação + Sugestões de CTAs */}
          <div className="p-4 rounded-2xl bg-[#111113] text-[#FAF8F4] border border-[#C7A96F]/40 space-y-2">
            <div className="flex items-center gap-2 font-mono text-[10px] uppercase tracking-wider text-[#C7A96F] font-bold">
              <CheckCircle2 className="w-3.5 h-3.5 text-[#C7A96F]" />
              CHAMADAS E TRECHOS SUGERIDOS AUTOMATICAMENTE
            </div>
            <p className="text-xs text-[#FAF8F4]/85 leading-relaxed">
              Você não precisa adivinhar o que alterar: o Marco Zero sugere as{" "}
              <strong className="text-[#FAF8F4]">chamadas para ação (CTA)</strong> e cada trecho que
              você deve completar no modelo — usando diretamente o seu{" "}
              <strong className="text-[#C7A96F]">
                Estudo de Público, Posicionamento, Linha Editorial e Mercado
              </strong>
              .
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
