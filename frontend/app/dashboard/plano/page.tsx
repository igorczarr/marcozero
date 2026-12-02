"use client";

import { useEffect, useState } from "react";
import { Target, CheckCircle2, Circle, Clock } from "lucide-react";

export default function PlanoPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    const fetchPlan = async () => {
      try {
        const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
        
        const res = await fetch(`${API_URL}/api/central/plan`, {
          headers: {
            "Authorization": `Bearer ${token}`
          }
        });
        
        if (res.ok) {
          const json = await res.json();
          setData(json);
        }
      } catch (err) {
        console.error("Erro ao checar plano:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchPlan();
  }, []);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="w-12 h-12 border-4 border-[#4A3B32]/30 border-t-[#C5A059] rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <div className="mb-8 border-b border-[#4A3B32]/30 pb-6">
        <h2 className="text-3xl font-playfair font-bold text-white mb-2 flex items-center gap-3">
          <Target className="w-8 h-8 text-[#C5A059]" />
          Seu Plano de Ação
        </h2>
        <p className="text-[#9CA3AF]">
          Abaixo está o seu mapa tático para os próximos 30 dias. 
          Estas missões foram customizadas para o momento atual do seu negócio.
        </p>
      </div>

      <div className="space-y-12">
        {data.weeks.map((week: any) => (
          <div key={week.number} className="bg-[#0B101E] border border-[#4A3B32]/30 rounded-xl overflow-hidden shadow-lg">
            {/* Header da Semana */}
            <div className="bg-[#162032] p-6 border-b border-[#4A3B32]/30">
              <div className="flex justify-between items-end mb-4">
                <div>
                  <span className="text-xs font-bold text-[#C5A059] uppercase tracking-widest block mb-1">
                    Semana {week.number} · {week.name}
                  </span>
                  <h3 className="text-xl font-bold text-white">{week.title}</h3>
                </div>
                <div className="text-right">
                  <span className="text-2xl font-bold text-white block">{week.done}/{week.total}</span>
                  <span className="text-xs text-neutral-500 uppercase tracking-wider">Concluídas</span>
                </div>
              </div>
              
              <div className="w-full bg-black/40 h-2 rounded-full overflow-hidden">
                <div 
                  className="bg-[#C5A059] h-full transition-all"
                  style={{ width: `${(week.done / Math.max(1, week.total)) * 100}%` }}
                />
              </div>
            </div>

            {/* Lista de Missões */}
            <div className="p-6">
              <div className="space-y-4">
                {week.missions.map((m: any) => (
                  <div key={m.id} className="flex gap-4 items-start p-4 bg-[#162032]/30 rounded-lg border border-[#4A3B32]/10">
                    <div className="mt-1">
                      {m.status === 'DONE' || m.status === 'NOT_APPLICABLE' ? (
                        <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                      ) : m.status === 'CURRENT' ? (
                        <div className="relative">
                          <Circle className="w-5 h-5 text-[#C5A059]" />
                          <div className="absolute inset-0 bg-[#C5A059]/20 rounded-full animate-ping" />
                        </div>
                      ) : m.status === 'SNOOZED' ? (
                        <Clock className="w-5 h-5 text-neutral-500" />
                      ) : (
                        <Circle className="w-5 h-5 text-neutral-600" />
                      )}
                    </div>
                    <div>
                      <h4 className={`font-bold ${
                        m.status === 'DONE' ? 'text-neutral-500 line-through' :
                        m.status === 'CURRENT' ? 'text-[#C5A059]' : 'text-white'
                      }`}>
                        {m.title}
                      </h4>
                      <p className="text-sm text-neutral-400 mt-1">{m.summary}</p>
                      
                      {m.status === 'CURRENT' && (
                        <span className="inline-block mt-3 text-xs bg-[#C5A059]/10 text-[#C5A059] px-2 py-1 rounded border border-[#C5A059]/20 font-bold uppercase tracking-wider">
                          Em foco
                        </span>
                      )}
                    </div>
                  </div>
                ))}

                {week.missions.length === 0 && (
                  <p className="text-neutral-500 text-center py-4">Sem missões alocadas para esta semana.</p>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
      
      {/* Marcos do Plano */}
      {data.milestones && data.milestones.length > 0 && (
        <div className="mt-12 bg-[#162032] border border-[#4A3B32]/30 rounded-xl p-8">
          <h3 className="text-xl font-bold text-white mb-6">Trilha de Marcos</h3>
          <div className="space-y-4">
            {data.milestones.map((ms: any) => (
              <div key={ms.key} className="flex justify-between items-center p-4 bg-black/20 rounded-lg border border-[#4A3B32]/20">
                <div className="flex items-center gap-3">
                  {ms.state === 'done' ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                  ) : ms.state === 'current' ? (
                    <div className="w-3 h-3 bg-[#C5A059] rounded-full shadow-[0_0_8px_rgba(197,160,89,0.5)] ml-1 mr-1" />
                  ) : (
                    <Circle className="w-5 h-5 text-neutral-700" />
                  )}
                  <span className={`font-bold ${ms.state === 'done' ? 'text-neutral-500' : ms.state === 'current' ? 'text-[#C5A059]' : 'text-neutral-400'}`}>
                    {ms.label}
                  </span>
                </div>
                <div className="text-xs font-bold tracking-widest text-neutral-500">
                  {ms.done}/{ms.total}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
