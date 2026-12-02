"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface VrticePreloaderProps {
  onComplete?: () => void;
  minDuration?: number; // em ms
}

export function VrticePreloader({ onComplete, minDuration = 2200 }: VrticePreloaderProps) {
  const [isVisible, setIsVisible] = useState(true);
  const [progress, setProgress] = useState(12);

  useEffect(() => {
    // Intervalo de carregamento simulado sofisticado
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(progressInterval);
          return 100;
        }
        const step = Math.floor(Math.random() * 18) + 10;
        return Math.min(100, prev + step);
      });
    }, 280);

    const timer = setTimeout(() => {
      setIsVisible(false);
      if (onComplete) {
        onComplete();
      }
    }, minDuration);

    return () => {
      clearInterval(progressInterval);
      clearTimeout(timer);
    };
  }, [minDuration, onComplete]);

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.div
          key="vrtice-preloader"
          initial={{ opacity: 1 }}
          exit={{ 
            opacity: 0, 
            scale: 1.04, 
            filter: "blur(8px)",
            transition: { duration: 0.7, ease: [0.16, 1, 0.3, 1] } 
          }}
          className="fixed inset-0 z-[9999] flex flex-col items-center justify-center bg-[#0A0A0A] text-[#F1ECE2] select-none"
        >
          {/* Luz Ambiente Sutil de Fundo */}
          <div className="absolute inset-0 pointer-events-none overflow-hidden flex items-center justify-center">
            <div className="w-[520px] h-[520px] rounded-full bg-gradient-to-tr from-[#141D33]/40 via-[#C8A970]/10 to-transparent blur-[120px]" />
          </div>

          <div className="relative flex flex-col items-center max-w-sm px-6">
            {/* SVG Oficial VRTICE com Traçado e Revelação Cinemática */}
            <div className="w-28 h-28 md:w-36 md:h-36 relative mb-8">
              <svg
                version="1.1"
                id="Camada_1"
                xmlns="http://www.w3.org/2000/svg"
                xmlnsXlink="http://www.w3.org/1999/xlink"
                viewBox="0 0 1080 1080"
                className="w-full h-full overflow-visible drop-shadow-[0_0_24px_rgba(200,169,112,0.35)]"
              >
                <defs>
                  <linearGradient id="vrticeGoldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#C8A970" />
                    <stop offset="50%" stopColor="#E2CA98" />
                    <stop offset="100%" stopColor="#8A6B34" />
                  </linearGradient>
                </defs>

                <g>
                  {/* Asa / Estrutura Principal do Ás de Espadas */}
                  <motion.path
                    initial={{ pathLength: 0, opacity: 0, fill: "rgba(200, 169, 112, 0)" }}
                    animate={{ 
                      pathLength: 1, 
                      opacity: 1, 
                      fill: "rgba(200, 169, 112, 0.95)",
                      transition: {
                        pathLength: { duration: 1.4, ease: [0.65, 0, 0.35, 1] },
                        opacity: { duration: 0.3 },
                        fill: { delay: 1.1, duration: 0.7, ease: "easeIn" }
                      }
                    }}
                    stroke="url(#vrticeGoldGrad)"
                    strokeWidth="10"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9
                      l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7
                      c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2
                      c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2
                      c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1
                      l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
                  />

                  {/* Vértice Inferior */}
                  <motion.polygon
                    initial={{ scale: 0, opacity: 0, fill: "rgba(200, 169, 112, 0)" }}
                    animate={{ 
                      scale: 1, 
                      opacity: 1, 
                      fill: "rgba(200, 169, 112, 0.95)",
                      transition: { delay: 0.8, duration: 0.6, ease: "easeOut" }
                    }}
                    stroke="url(#vrticeGoldGrad)"
                    strokeWidth="8"
                    points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
                  />
                </g>
              </svg>
            </div>

            {/* Tipografia Soberana e Status */}
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0, transition: { delay: 0.3, duration: 0.8 } }}
              className="text-center"
            >
              <h2 className="font-serif tracking-[0.28em] text-[#F1ECE2] text-xs uppercase font-semibold">
                V R T I C E &nbsp; &bull; &nbsp; O R I O N
              </h2>
              <p className="text-[10px] tracking-[0.2em] text-[#C8A970] uppercase mt-1.5 font-mono opacity-85">
                Auditoria de Presença Digital
              </p>
            </motion.div>

            {/* Micro Barra de Progresso Fina */}
            <div className="w-48 h-[2px] bg-white/10 rounded-full mt-6 overflow-hidden">
              <motion.div
                className="h-full bg-gradient-to-r from-[#141D33] via-[#C8A970] to-[#E2CA98]"
                style={{ width: `${progress}%` }}
                transition={{ ease: "easeOut" }}
              />
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
