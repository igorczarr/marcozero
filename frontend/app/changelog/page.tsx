import Link from "next/link";
import { ArrowLeft, CheckCircle2 } from "lucide-react";

export const metadata = {
  title: "Atualizações",
  description: "Histórico público de melhorias e novas funcionalidades do Marco Zero.",
};

const RELEASES = [
  {
    version: "v2.1 · Fase 4",
    date: "Novembro 2026",
    title: "Plano para Agências e Consultorias, Comparativos por Segmento e Planos Anuais",
    items: [
      "Ambiente multi-clientes para agências e consultorias com exportação dos 4 Estudos em PDF com a própria marca (Estudo de Público, Posicionamento, Linha Editorial 60/40 e Roteiros).",
      "Comparativos de desempenho anonimizados por área de atuação com total conformidade com a LGPD.",
      "Pesquisa de satisfação integrada ao produto e contratação simplificada dos planos (Acesso Marco Zero, Consultoria Estratégica e Agências) via Pix ou Cartão.",
    ],
  },
  {
    version: "v2.1 · Fase 3",
    date: "Novembro 2026",
    title: "Acervo de Depoimentos e Provas (LGPD), Previsibilidade de Receita e Resumo Semanal",
    items: [
      "Acervo de Provas e Resultados organizado por dúvida do cliente, com validação de permissão LGPD e inclusão fácil nos roteiros do Estúdio.",
      "Simulador de Previsibilidade de Receita com Clientes Fiéis e acompanhamento do equilíbrio editorial (60% Marca e Autoridade / 40% Vendas).",
      "Ranking dos modelos da Biblioteca que geraram mais resultado, Roteiro de Atendimento no Direct com link rastreável para WhatsApp e Resumo Semanal pronto para compartilhar.",
    ],
  },
  {
    version: "v2.1 · Fase 2",
    date: "Novembro 2026",
    title: "Integração entre Estudo de Público, Radar de Mercado e Swipe File com 520+ Modelos",
    items: [
      "Catalogação de mais de 520 modelos no Swipe File classificados por objetivo de venda e momento de decisão do cliente.",
      "Avaliação de potencial de alcance com revisão de clareza, indicação visual dos campos de moldagem e dicas práticas de gravação.",
      "Aprendizado de Estilo: cada edição que você faz ajuda a plataforma a manter seu vocabulário e seu tom de voz nos próximos roteiros.",
    ],
  },
  {
    version: "v2.1 · Fase 1",
    date: "Novembro 2026",
    title: "Nova Página Inicial, Exemplos de Moldagem por Área e Navegação Simplificada",
    items: [
      "Nova página inicial com exemplos interativos de moldagem com o Swipe File para diferentes áreas profissionais e simulador de alcance de roteiros.",
      "Separação clara entre a página de apresentação (/) e a tela de entrada (/login), com leitura confortável em tema claro.",
      "Organização do menu principal nas 5 áreas essenciais: Início, Público e Estratégia, Radar de Mercado, Estúdio e Swipe File, e Resultados.",
      "Páginas dedicadas para Estudo de Público (/dashboard/persona), Radar de Mercado (/dashboard/radar) e Segurança e Privacidade (/seguranca).",
    ],
  },
  {
    version: "v2.1 · Fase 0",
    date: "Novembro 2026",
    title: "Fontes Reais no Radar de Mercado e Pesquisa de Público Multi-Canais",
    items: [
      "Remoção de exemplos fictícios no Radar de Mercado: todas as oportunidades vêm exclusivamente de fontes públicas verificáveis.",
      "Pesquisa de Público em múltiplos canais (Amazon, YouTube, Reddit, Reclame Aqui, Google Meu Negócio e buscas no Google) com relatório transparente de coleta.",
      "Armazenamento inteligente por segmento com remoção automática de dados pessoais em conformidade com a LGPD.",
      "Padronização visual e técnica da marca Marco Zero em toda a plataforma.",
    ],
  },
];

export default function ChangelogPage() {
  return (
    <div className="min-h-screen bg-[#F3EFE6] text-[#261810] font-montserrat">
      <header className="border-b border-[#3E2B1E]/10 bg-[#FAF8F4]/90 backdrop-blur-md">
        <div className="mz-shell h-16 flex items-center justify-between">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-semibold text-[#6E5D4F] hover:text-[#261810] transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Voltar para marco zero.
          </Link>
          <Link
            href="/trial"
            className="px-4 py-1.5 rounded-full bg-[#261810] text-[#FAF8F4] text-xs font-semibold"
          >
            Testar 7 dias
          </Link>
        </div>
      </header>

      <main className="mz-shell py-14 sm:py-20 space-y-12">
        <div className="space-y-3 max-w-2xl">
          <div className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-semibold">
            HISTÓRICO DE ATUALIZAÇÕES · MARCO ZERO
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[#090909]">
            Evolução da Plataforma
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
            Acompanhe de forma simples e transparente as melhorias e novas ferramentas liberadas
            no Marco Zero.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 2xl:grid-cols-3 gap-6">
          {RELEASES.map((rel) => (
            <article
              key={rel.version}
              className="p-7 sm:p-8 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-5 flex flex-col justify-between"
            >
              <div className="space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-[#3E2B1E]/10">
                  <span className="px-3 py-1 rounded-full bg-[#C7A96F]/18 font-mono text-[11px] font-semibold text-[#8A6832]">
                    {rel.version}
                  </span>
                  <span className="font-mono text-xs text-[#6E5D4F]">{rel.date}</span>
                </div>
                <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909]">
                  {rel.title}
                </h2>
                <ul className="space-y-2.5 text-xs sm:text-sm text-[#56463A] leading-relaxed">
                  {rel.items.map((item) => (
                    <li key={item} className="flex items-start gap-2.5">
                      <CheckCircle2 className="w-4 h-4 text-[#8A6832] shrink-0 mt-0.5" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </article>
          ))}
        </div>
      </main>
    </div>
  );
}
