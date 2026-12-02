import { PartnerScaleHub } from "@/components/dashboard/marco-zero/PartnerScaleHub";

export const metadata = {
  title: "Agências, Comparativos e Planos",
  description:
    "Gestão de múltiplos clientes com exportação personalizada, comparativos anonimizados por segmento (LGPD) e índice de satisfação.",
};

export default function PartnerPage() {
  return (
    <div className="w-full">
      <PartnerScaleHub />
    </div>
  );
}
