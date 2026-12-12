import Link from "next/link";
import { ArrowLeft, FileText, Scale, ShieldCheck, RefreshCw, Lock } from "lucide-react";

export const metadata = {
  title: "Termos de Uso e Políticas",
  description:
    "Termos de uso, política de cancelamento, garantia de 15 dias, governança de fontes públicas e conformidade LGPD do Marco Zero.",
};

const SECTIONS = [
  {
    code: "01 · OBJETO",
    icon: FileText,
    title: "1. Objeto e Natureza da Plataforma",
    content:
      "O Marco Zero é uma plataforma de inteligência estratégica, pesquisa de público por evidências públicas verificáveis (Motor PRISMA v3), monitoramento de mercado (Radar Vivo 24h e Radar Internacional) e estúdio de moldagem autoral sobre acervo de resposta direta (Swipe File). O software entrega inteligência, estruturação e rastreamento comercial; a execução final e a assinatura autoral permanecem sob controle e responsabilidade do cliente.",
  },
  {
    code: "02 · TESTE & GARANTIA",
    icon: RefreshCw,
    title: "2. Teste Gratuito (7 Dias), Assinatura e Garantia de 15 Dias",
    content:
      "Os planos de assinatura mensal ou anual (Pro, Crescimento e Partner) contam com 7 dias de teste gratuito sem exigência de cartão de crédito. Após a contratação paga, o assinante dispõe de 15 dias de garantia incondicional para solicitar reembolso integral diretamente pelos canais de suporte, sem burocracia ou fidelidade oculta. O cancelamento de renovações futuras pode ser feito a qualquer momento antes da próxima cobrança.",
  },
  {
    code: "03 · CONSULTORIA",
    icon: Scale,
    title: "3. Consultoria Estratégica Avulsa (Escopo Fechado)",
    content:
      "A Consultoria Estratégica Avulsa (R$ 1.000, pagamento único) é um serviço independente da assinatura de software. Inclui 1 reunião individual de alinhamento estratégico, apresentação executiva em slides e 4 Estudos curados em PDF (Público, Posicionamento & Marca, Linha Editorial e Textos de Vendas). Por envolver alocação de consultor sênior e entrega intelectual sob medida, o reembolso segue os termos do Código de Defesa do Consumidor antes do início da execução ou entrega dos estudos.",
  },
  {
    code: "04 · DADOS & LGPD",
    icon: Lock,
    title: "4. Governança de Fontes Públicas, Privacidade e LGPD",
    content:
      "As pesquisas do Motor PRISMA v3 utilizam exclusivamente sinais públicos indexados e APIs oficiais/licenciadas, com remoção automática de dados pessoais identificáveis (nomes, perfis e e-mails) antes de qualquer armazenamento em cache de subnicho, em conformidade com a Lei Geral de Proteção de Dados (Lei nº 13.709/2018). Todos os estudos, posicionamentos e estratégias do seu negócio ficam isolados por workspace (multi-tenant) e nunca são compartilhados com concorrentes.",
  },
  {
    code: "05 · CONSELHOS & ÉTICA",
    icon: ShieldCheck,
    title: "5. Conformidade Regulatória e Propriedade Intelectual",
    content:
      "O Guardião de Marca (Brand Guard) auxilia na detecção de clichês e expressões vedadas por conselhos profissionais (CFM, CFO, OAB, CRP, CFC, CVM e CONAR), mas não substitui a revisão ética final do profissional habilitado. Todo conteúdo moldado pelo usuário a partir dos modelos do Swipe File pertence integralmente ao cliente para uso comercial em sua marca.",
  },
];

export default function TermosPage() {
  return (
    <div className="min-h-screen bg-[#F3EFE6] text-[#261810] font-montserrat selection:bg-[#C7A96F] selection:text-[#090909]">
      <header className="border-b border-[#3E2B1E]/10 bg-[#FAF8F4]/90 backdrop-blur-md sticky top-0 z-30">
        <div className="mz-shell h-16 flex items-center justify-between">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-semibold text-[#6E5D4F] hover:text-[#261810] transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Voltar para marco zero.
          </Link>
          <div className="flex items-center gap-3">
            <Link
              href="/seguranca"
              className="text-xs font-semibold text-[#56463A] hover:text-[#090909] transition-colors"
            >
              Segurança e LGPD
            </Link>
            <Link
              href="/login"
              className="px-4 py-1.5 rounded-full bg-[#111113] text-[#FAF8F4] text-xs font-semibold hover:bg-[#261810] transition-colors"
            >
              Entrar
            </Link>
          </div>
        </div>
      </header>

      <main className="mz-shell py-14 sm:py-20 space-y-12 max-w-4xl mx-auto">
        <div className="space-y-4">
          <div className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-bold">
            GOVERNANÇA CONTRATUAL · MARCO ZERO
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[#090909] leading-tight">
            Termos de Uso, Políticas de Cancelamento e Privacidade
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
            Regras claras, sem letras miúdas. Abaixo estão as condições que regem o uso da
            plataforma Marco Zero, o período de teste gratuito, a garantia de 15 dias e a proteção
            dos seus dados.
          </p>
        </div>

        <div className="space-y-5">
          {SECTIONS.map((sec) => {
            const Icon = sec.icon;
            return (
              <section
                key={sec.code}
                className="p-6 sm:p-8 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 shadow-xs space-y-3"
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="inline-flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                    <Icon className="w-4 h-4" />
                    {sec.code}
                  </div>
                </div>
                <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[#090909]">
                  {sec.title}
                </h2>
                <p className="text-xs sm:text-sm text-[#56463A] leading-relaxed">{sec.content}</p>
              </section>
            );
          })}
        </div>

        <div className="p-6 rounded-2xl bg-[#FAF8F4] border border-[#3E2B1E]/12 flex flex-col sm:flex-row sm:items-center justify-between gap-4 text-xs text-[#56463A]">
          <span>Última atualização: Dezembro de 2026 · Operação Brasil (LGPD).</span>
          <Link
            href="/trial?plan=growth&cycle=monthly"
            className="font-bold text-[#8A6832] hover:text-[#261810] underline underline-offset-4"
          >
            Iniciar 7 dias gratuitos sem cartão →
          </Link>
        </div>
      </main>
    </div>
  );
}
