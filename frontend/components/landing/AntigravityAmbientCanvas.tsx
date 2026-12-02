"use client";

import React, { useEffect, useRef } from "react";

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  baseRadius: number;
  phase: number;
  gold: boolean;
}

/**
 * Campo Ambiente Interativo Estilo Google Antigravity / DeepMind.
 * Partículas em gravidade zero, filamentos de conexão harmônica e ondas sutis
 * que reagem organicamente ao movimento do cursor a 60fps.
 */
export function AntigravityAmbientCanvas() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const mouse = { x: width * 0.5, y: height * 0.35, active: false };

    const count = Math.min(72, Math.max(38, Math.floor((width * height) / 22000)));
    const particles: Particle[] = Array.from({ length: count }, (_, idx) => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.32,
      vy: -0.12 - Math.random() * 0.28, // leve flutuação antigravidade ascendente
      baseRadius: 1.2 + Math.random() * 1.9,
      phase: Math.random() * Math.PI * 2,
      gold: idx % 3 !== 0,
    }));

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };

    const handleMouseMove = (e: MouseEvent) => {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
      mouse.active = true;
    };

    window.addEventListener("resize", handleResize);
    window.addEventListener("mousemove", handleMouseMove, { passive: true });

    let tick = 0;

    const render = () => {
      tick += 0.012;
      ctx.clearRect(0, 0, width, height);

      // 1. Ondas harmônicas sutis estilo Google I/O / Antigravity
      for (let w = 0; w < 2; w++) {
        ctx.beginPath();
        const yBase = height * (0.3 + w * 0.36);
        for (let x = 0; x <= width; x += 24) {
          const y =
            yBase +
            Math.sin(x * 0.0028 + tick + w * 1.7) * 28 +
            Math.cos(x * 0.0014 - tick * 0.7) * 18;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.strokeStyle =
          w === 0 ? "rgba(199, 169, 111, 0.14)" : "rgba(62, 43, 30, 0.065)";
        ctx.lineWidth = 1.1;
        ctx.stroke();
      }

      // 2. Atualização física das partículas em gravidade zero
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx + Math.sin(tick + p.phase) * 0.14;
        p.y += p.vy;

        // Repulsão suave de campo antigravitacional ao redor do cursor
        if (mouse.active) {
          const dx = p.x - mouse.x;
          const dy = p.y - mouse.y;
          const distSq = dx * dx + dy * dy;
          const maxDist = 175;
          if (distSq < maxDist * maxDist && distSq > 1) {
            const dist = Math.sqrt(distSq);
            const force = (1 - dist / maxDist) * 0.65;
            p.x += (dx / dist) * force;
            p.y += (dy / dist) * force;
          }
        }

        // Wrap-around nas bordas
        if (p.y < -20) p.y = height + 20;
        if (p.y > height + 20) p.y = -20;
        if (p.x < -20) p.x = width + 20;
        if (p.x > width + 20) p.x = -20;

        const pulse = 0.8 + Math.sin(tick * 2 + p.phase) * 0.25;
        const radius = p.baseRadius * pulse;

        ctx.beginPath();
        ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
        ctx.fillStyle = p.gold
          ? "rgba(138, 104, 50, 0.34)"
          : "rgba(38, 24, 16, 0.20)";
        ctx.fill();

        // 3. Filamentos de constelação entre nós próximos
        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dx = p.x - p2.x;
          const dy = p.y - p2.y;
          const distSq = dx * dx + dy * dy;
          if (distSq < 135 * 135) {
            const alpha = (1 - Math.sqrt(distSq) / 135) * 0.13;
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = `rgba(138, 104, 50, ${alpha.toFixed(3)})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }
      }

      animationFrameId = window.requestAnimationFrame(render);
    };

    animationFrameId = window.requestAnimationFrame(render);

    return () => {
      window.cancelAnimationFrame(animationFrameId);
      window.removeEventListener("resize", handleResize);
      window.removeEventListener("mousemove", handleMouseMove);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-0 w-full h-full opacity-90"
    />
  );
}
