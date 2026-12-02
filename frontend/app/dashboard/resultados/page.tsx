import { ConversionLoopHub } from "@/components/dashboard/marco-zero/ConversionLoopHub";

export const metadata = {
  title: "Resultados e Provas",
  description:
    "Depoimentos e provas por objeção (LGPD), Simulador de Clientes Fiéis, modelos que mais geram contatos e Relatório Semanal compartilhável.",
};

export default function ResultadosPage() {
  return (
    <div className="w-full">
      <ConversionLoopHub />
    </div>
  );
}
