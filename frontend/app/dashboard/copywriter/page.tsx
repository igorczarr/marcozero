"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function CopywriterRedirectPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/dashboard/conteudo");
  }, [router]);

  return (
    <div className="min-h-[50vh] flex items-center justify-center text-sm text-[var(--mz-muted)]">
      O Olavo agora atua diretamente dentro de Plano &amp; Calendário (Estúdio). Redirecionando...
    </div>
  );
}
