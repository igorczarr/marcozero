import { StrategyHub } from "@/components/dashboard/marco-zero/StrategyHub";

export const metadata = {
  title: "Estratégia & Inteligência de Marca",
  description: "Fundação canônica do negócio, estudo estratégico em 5 volumes e sua página manufaturada sob medida.",
};

export default function EstrategiaPage() {
  return (
    <div className="mx-auto w-full max-w-[1720px] px-2 sm:px-4 lg:px-6">
      <StrategyHub />
    </div>
  );
}
