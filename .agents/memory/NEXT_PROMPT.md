/plan /grill-me

A memória em `.agents/memory/` (`SHORT.md`, `MEDIUM.md`, `LONG.md`, `INTELLIGENCE.md`) está atualizada com o encerramento completo da **Auditoria 03 (Fases 1–6)** e a entrega da **Entrega 01** do Marco Zero 2.0 (`HEAD` preservado em `9ec6038`, `0cf52e8` e `9ec6038` apenas locais sem `git push`, zero código de produção alterado):

- **Artefatos completos fora do repositório:**
  - Auditorias 01–02 + capturas (`C:\Users\igorc\.gemini\antigravity\brain\35fdd1b6-f8ef-4bee-af4f-797e6128fd74\`): `01_INVENTARIO_TECNICO_MARCO_ZERO.md`, `02_VALIDACAO_ACHADOS_MARCO_ZERO.md`, `03_capturas\` (`39/39` rotas × 4 resoluções + `_estados_e_jornadas` com 15 PNGs) e `scratch\atlas_telemetry.json`.
  - Auditoria 03 + Marco Zero 2.0 (`C:\Users\igorc\.gemini\antigravity\brain\7824b534-1a86-4507-90e5-d3b4c04e4dc0\`): `03_ATLAS_VISUAL_MARCO_ZERO.md`, `03_MATRIZ_UX_UI_MARCO_ZERO.md` (5 tarefas, benchmark e catálogo P0–P4 com 10 campos) e `PRODUCT_STRATEGY_VISION_MARCO_ZERO_2_0.md` (Entrega 01).
- **Decisões travadas na Entrega 01 (aguardando validação/aprovação):**
  - `LONG.md` preservado intacto; evoluções `ADR-05` (50/50 sob demanda), `ADR-07` (`@instagram` não bloqueante) e `ADR-08` (6 áreas + Copilot) registradas apenas como propostas 2.0 até validação nas Fases 01–02.
  - **Trilha 0 (Hotfix P0 de Estabilização)** destacada em paralelo à Fase 01 para não segurar correções críticas atrás do Discovery/Prototipação.
- **Próxima decisão atômica (conduza o `/grill-me` a partir daqui):**
  1. Confirmar aprovação/ajustes de `PRODUCT_STRATEGY_VISION_MARCO_ZERO_2_0.md` e iniciar a **Trilha 0 (Hotfix P0 em código)** — corrigindo exclusivamente `MZ-P0-01` (6 rotas públicas em `TenantContext.tsx`), `MZ-P0-02`/`MZ-P0-03` (`AccessContext.is_consulting` + billing guards nos 8 roteadores + 3 rotas PRISMA) e `MZ-P0-04` (`/dashboard/integracoes` conectado a `routers/integrations.py` sem token em `localStorage`), com testes pytest/verify-fast antes do `git push`; **e/ou**
  2. Avançar na documentação de produto para a **Entrega 02 — Blueprint de Experiência** (Arquitetura de Informação das 6 áreas, Brand Memory, onboarding progressivo e fluxos das jornadas sem split-brain e sem overflow tablet/mobile).
