"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AuthenticateWithRedirectCallback } from "@clerk/nextjs";

export default function ClerkSsoCallbackPage() {
  const [stalled, setStalled] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setStalled(true), 9000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="min-h-screen w-screen bg-[#F3EFE6] text-[#261810] flex flex-col items-center justify-center p-6 font-montserrat">
      <div className="max-w-sm w-full rounded-3xl bg-[#FAF8F4] border border-[#C7A96F]/35 p-8 text-center shadow-[0_24px_60px_-20px_rgba(38,24,16,0.16)]">
        <div className="w-10 h-10 mx-auto mb-4 rounded-full border-2 border-[#C7A96F]/30 border-t-[#8A6832] animate-spin" />
        <h1 className="font-abhaya text-2xl font-bold tracking-tight lowercase text-[#261810]">
          marco zero.
        </h1>
        <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-[#8A6832] mt-1">
          Validando identidade e plano...
        </p>
        <p className="text-xs text-[#6E5D4F] mt-3 leading-relaxed">
          Conferindo sua autenticação via Clerk e sincronizando seu acesso ao painel.
        </p>
        {stalled && (
          <div className="mt-5 pt-4 border-t border-[#C7A96F]/25 space-y-2">
            <p className="text-[11px] text-[#6E5D4F]">
              A autenticação demorou mais que o esperado.
            </p>
            <Link
              href="/login?logged_out=1"
              className="inline-block px-4 py-2 rounded-xl bg-[#261810] text-[#FAF8F4] text-xs font-bold hover:opacity-90"
            >
              Voltar ao login
            </Link>
          </div>
        )}
      </div>

      <AuthenticateWithRedirectCallback
        signInForceRedirectUrl="/login?clerk_sync=1"
        signUpForceRedirectUrl="/login?clerk_sync=1"
        signInFallbackRedirectUrl="/login?clerk_sync=1"
        signUpFallbackRedirectUrl="/login?clerk_sync=1"
      />
      <div id="clerk-captcha" />
    </div>
  );
}
