"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function RetiredStudyRedirectPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/dashboard/meu-negocio");
  }, [router]);

  return null;
}
