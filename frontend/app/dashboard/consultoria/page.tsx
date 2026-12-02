import { Metadata } from "next";
import { ConsultoriaHub } from "@/components/dashboard/marco-zero/ConsultoriaHub";

export const metadata: Metadata = {
  title: "Consultoria e Estudos | Marco Zero",
  description:
    "Apresentação interativa em slides e download dos 4 estudos em PDF (Público, Marca, Linha Editorial 60/40 e Textos de Vendas) para acompanhamento da reunião de consultoria.",
};

export default function ConsultoriaPage() {
  return (
    <div className="w-full py-4">
      <ConsultoriaHub />
    </div>
  );
}
