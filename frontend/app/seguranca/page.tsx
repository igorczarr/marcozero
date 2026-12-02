import Link from "next/link";
import { ArrowLeft, CheckCircle2, Database, Lock, ShieldCheck, UserCheck } from "lucide-react";

export const metadata = {
  title: "Segurança, Privacidade e LGPD",
  description:
    "Compromisso com fontes verificáveis, proteção de dados LGPD e segurança de conta do Marco Zero.",
};

const PILLARS = [
  {
    icon: ShieldCheck,
    code: "INT-01",
    title: "Fontes Reais e Verificáveis no Radar de Mercado",
    description:
      "Nenhuma notícia, volume de busca ou estatística de mercado é inventada pela plataforma. Toda sugestão vem de fontes públicas verificáveis (Google Trends, Google Notícias, YouTube e artigos científicos com DOI) ou de materiais cadastrados por você.",
  },
  {
    icon: Database,
    code: "INT-02",
    title: "Estudo de Público com Transparência por Fonte",
    description:
      "A pesquisa em múltiplas fontes (Amazon, YouTube, Reddit, Reclame Aqui, Google Meu Negócio e buscas no Google) funciona de forma independente. Se alguma fonte estiver indisponível no momento, o estudo informa claramente quais canais foram consultados e quantos comentários reais foram analisados.",
  },
  {
    icon: UserCheck,
    code: "LGPD-01",
    title: "Proteção de Dados e Anonimização (LGPD)",
    description:
      "Para proteger a privacidade e seguir a LGPD, todos os comentários públicos analisados nos estudos passam por limpeza automática que remove nomes pessoais, perfis e e-mails antes de serem salvos.",
  },
  {
    icon: Lock,
    code: "SEC-01",
    title: "Ambientes Isolados e Autenticação em Duas Etapas (2FA)",
    description:
      "Cada negócio funciona em um ambiente separado e protegido. Contas administrativas e de equipe contam com autenticação em duas etapas via Google Authenticator (2FA), com controle de acesso seguro.",
  },
];

export default function SegurancaPage() {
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
            href="/login"
            className="px-4 py-1.5 rounded-full bg-[#261810] text-[#FAF8F4] text-xs font-semibold"
          >
            Entrar
          </Link>
        </div>
      </header>

      <main className="mz-shell py-14 sm:py-20 space-y-12">
        <div className="space-y-4 max-w-2xl">
          <div className="font-mono text-[11px] uppercase tracking-[0.18em] text-[#8A6832] font-semibold">
            SEGURANÇA E TRANSPARÊNCIA · MARCO ZERO
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[#090909] leading-tight">
            Segurança de Dados, Fontes Verificáveis e LGPD
          </h1>
          <p className="text-sm sm:text-base text-[#56463A] leading-relaxed">
            Um bom software começa pelo respeito à veracidade das informações e à privacidade de
            quem usa a plataforma. Veja como cuidamos dos seus dados no Marco Zero.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
          {PILLARS.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.code}
                className="p-7 rounded-3xl bg-[#FFFFFF] border border-[#3E2B1E]/12 space-y-4"
              >
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-2xl bg-[#C7A96F]/16 border border-[#8A6832]/25 flex items-center justify-center text-[#8A6832]">
                    <Icon className="w-5 h-5" />
                  </div>
                  <span className="font-mono text-[11px] text-[#6E5D4F]">{item.code}</span>
                </div>
                <h2 className="font-abhaya text-2xl font-bold text-[#090909]">{item.title}</h2>
                <p className="text-xs sm:text-sm text-[#56463A] leading-relaxed">
                  {item.description}
                </p>
              </div>
            );
          })}
        </div>

        <div className="p-6 sm:p-8 rounded-3xl bg-[#FAF8F4] border border-[#3E2B1E]/12 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-[#261810]">
            <CheckCircle2 className="w-4 h-4 text-[#8A6832]" />
            Verificação Contínua
          </div>
          <p className="text-xs sm:text-sm text-[#56463A] leading-relaxed">
            As regras de validação de fontes públicas e remoção de dados pessoais nos estudos de
            público são verificadas automaticamente em nossos testes antes de cada atualização.
          </p>
        </div>
      </main>
    </div>
  );
}
