"use client";

import { motion } from "framer-motion";

interface ScoreGaugeProps {
  score: number; // 0 to 100
  bandLabel: string; // ex: "Em construção", "Boa base", etc.
  comparison?: string | null; // Apenas se houver >= 300 resultados reais
}

export function ScoreGauge({ score, bandLabel, comparison }: ScoreGaugeProps) {
  // Configuração do arco semi-circular (180 graus)
  const radius = 88;
  const circumference = Math.PI * radius;
  const strokeDashoffset = circumference - (Math.min(100, Math.max(0, score)) / 100) * circumference;

  return (
    <div
      role="img"
      aria-label={`Pontuação de presença digital: ${score} de 100. Faixa: ${bandLabel}`}
      className="relative flex flex-col items-center justify-center p-6 rounded-2xl bg-gradient-to-b from-[#141D33]/60 via-[#0A0A0A]/90 to-[#0A0A0A] border border-[#C8A970]/30 shadow-2xl backdrop-blur-md"
    >
      {/* Luz ambiente dourada/neutra */}
      <div className="absolute top-10 w-44 h-44 bg-[#C8A970]/10 rounded-full blur-3xl pointer-events-none" />

      {/* Rótulo da Faixa (Acessível e sem alarmismo) */}
      <div className="flex items-center gap-2 mb-4">
        <span className="inline-block w-2 h-2 rounded-full bg-[#C8A970]" />
        <span className="text-xs font-mono tracking-widest uppercase text-[#E2CA98] font-semibold">
          {bandLabel}
        </span>
      </div>

      {/* SVG do Velocímetro Semi-Circular */}
      <div className="relative w-64 h-36 flex items-end justify-center overflow-visible">
        <svg viewBox="0 0 200 115" className="w-full h-full overflow-visible" aria-hidden="true">
          <defs>
            <linearGradient id="gaugeTrack" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#94A3B8" />   {/* Neutro */}
              <stop offset="50%" stopColor="#E2CA98" />  {/* Ouro Suave */}
              <stop offset="100%" stopColor="#C8A970" /> {/* Ouro Orion */}
            </linearGradient>
          </defs>

          {/* Arco de Fundo (Trilha Vazia) */}
          <path
            d="M 12 105 A 88 88 0 0 1 188 105"
            fill="none"
            stroke="rgba(255, 255, 255, 0.12)"
            strokeWidth="12"
            strokeLinecap="round"
          />

          {/* Arco de Preenchimento da Pontuação Real */}
          <motion.path
            d="M 12 105 A 88 88 0 0 1 188 105"
            fill="none"
            stroke="url(#gaugeTrack)"
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.2, ease: "easeOut" }}
          />
        </svg>

        {/* Leitura Numérica Central */}
        <div className="absolute -bottom-2 flex flex-col items-center">
          <div className="flex items-baseline gap-1">
            <span className="text-5xl font-serif font-bold text-[#F1ECE2] tracking-tight">
              {score}
            </span>
            <span className="text-sm font-mono text-[#F1ECE2]/50">/100</span>
          </div>
          <span className="text-[11px] font-mono tracking-wider uppercase text-[#C8A970] mt-1">
            Índice de Presença Digital
          </span>
        </div>
      </div>

      {/* Comparação com outros (percentil real) SOMENTE se houver dados reais suficientes */}
      {comparison && (
        <div className="w-full mt-6 pt-4 border-t border-white/10 text-center">
          <p className="text-xs text-[#E2CA98]/90 font-mono">
            {comparison}
          </p>
        </div>
      )}

      {!comparison && (
        <div className="w-full mt-6 pt-3 border-t border-white/10 text-center">
          <p className="text-[11px] text-[#F1ECE2]/60 font-sans">
            Diagnóstico individual calculado com base nas suas 7 respostas
          </p>
        </div>
      )}
    </div>
  );
}
