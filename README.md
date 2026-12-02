# Marco Zero

**Plataforma de Inteligência Estratégica, Pesquisa de Persona por Evidência Real (VoC), Radar Vivo e Moldagem Autoral via Swipe File.**

> **Tese v2.1 (Modelo 85/15):** A inteligência do Marco Zero executa 85% do trabalho pesado — minerando dores reais da audiência (Amazon, YouTube, Reddit, X, Reclame Aqui, SEO), monitorando sinais públicos verificáveis no Radar Vivo e moldando estruturas comprovadas do Swipe File na voz do cliente — enquanto o cliente entende o porquê estratégico (*Raio-X*), aplica seus 15% autorais e executa conteúdo orgânico que converte seguidores em fãs e clientes.

---

## Arquitetura Central (Triangulação Marco Zero)

1. **Estudo de Persona por Evidência Real (`modules/persona_engine/`, `routers/persona_engine.py`, `modules/prisma_engine/`)**
   - Coleta multi-fonte com isolamento de falhas, diagnóstico transparente por fonte (`source_diagnostics`) e **Cache de Inteligência por Nicho** (`modules/persona_engine/niche_cache.py`) anonimizado (LGPD).
   - Fontes suportadas: Amazon Reviews, YouTube (BR/EN/ES), Reddit, X, Reclame Aqui, Google Meu Negócio, Google Autocomplete/SEO e Google Trends.
2. **Radar Vivo (`modules/radar/scout.py`, `modules/radar/scout_service.py`, `modules/radar/engine.py`, `routers/radar.py`)**
   - Coleta exclusiva de sinais públicos verificáveis (**zero dados sintéticos ou manchetes hardcoded**): Google Trends BR, Google Notícias (24h), Google Autocomplete (pt-BR), YouTube (24h) e estudos científicos no Europe PMC (com DOI).
3. **Swipe File & Estúdio de Conteúdo (`database/swipefile/`, `modules/swipefile/`, `modules/content_forge/`, `routers/library.py`, `routers/content_studio.py`)**
   - Acervo proprietário de 230+ peças clássicas de resposta direta usadas para moldar Linha Editorial, Plano de Conteúdo, Roteiros de Reels e Carrosséis autorais.
4. **Frontend Next.js (`frontend/`)**
   - Identidade visual oficial Marco Zero (tema claro *Sovereign* como padrão, com suporte ao modo escuro).

---

## Execução Local

### Backend (FastAPI)
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```

### Testes Automatizados
```bash
pytest tests/test_fase0_integrity_and_persona_cache.py tests/test_marco_zero_core.py -v
```

---

## Estrutura do Repositório

- `main.py` — Aplicação FastAPI e registro de rotas.
- `api/` — Dependências de autenticação e schemas Pydantic.
- `config/` — Configurações centralizadas (`config/settings.py`).
- `database/` — Modelos SQLAlchemy, conexão, migrações (`alembic/`), ChromaDB e acervo `swipefile/`.
- `modules/` — Motores de domínio (`persona_engine`, `prisma_engine`, `radar`, `swipefile`, `content_forge`, `central`, `billing`, `analytics`).
- `routers/` — Endpoints REST da API.
- `frontend/` — Aplicação Next.js (App Router).
- `tests/` — Suíte de testes automatizados (`pytest`).
- `archive/legacy/` — Scripts históricos e artefatos de debug arquivados fora da raiz.
