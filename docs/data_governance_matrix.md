# Matriz de Governança e Sustentabilidade Comercial das Fontes de Dados (P0.1)

Auditoria técnica e regulatória das 9 fontes configuradas em `modules/prisma_engine/collectors/sources.py` e no Radar Vivo (`modules/radar/scout.py`).

## Modo Padrão em Produção: `COLLECTOR_COMPLIANCE_MODE=strict_commercial`

Quando ativo (padrão de produção), o motor **desativa automaticamente** endpoints comunitários sem licença comercial (`api.pullpush.io`) e raspadores não-oficiais (`ddgs`), operando exclusivamente com APIs oficiais/licenciadas e cache anonimizado de subnicho.

| Fonte | Mecanismo Atual | Tier de Conformidade | Estrutura de Custo / Quota | Política P0.1 Aplicada |
|---|---|---|---|---|
| **Google Autocomplete** | `suggestqueries.google.com` | Tier 1 (Público / Estável) | Sem custo direto; sujeito a rate-limit | Ativo com cache 24h por query e reutilização por subnicho. |
| **YouTube** | YouTube Data API v3 (`YOUTUBE_API_KEY`) | Tier 1 (API Oficial) | 10.000 unidades/dia padrão (`search.list` = 100u) | Ativo com rastreamento de `youtube_units` no `WorkspaceUsageLedger` e degradação `skipped` sem chave. |
| **Google Meu Negócio** | Serper Places API (`SERPER_API_KEY`) | Tier 1 (Indexação Licenciada) | ~US\$ 0,001/query (Serper) | Ativo com teto de queries por estudo; planejada migração opcional para Google Places API oficial. |
| **Reclame Aqui** | Serper `site:reclameaqui.com.br` | Tier 1 (Busca Pública Indexada) | ~US\$ 0,001/query (Serper) | Fallback `ddgs` bloqueado em `strict_commercial`. Apenas snippets públicos indexados com URL verificável. |
| **Amazon Brasil** | Serper `site:amazon.com.br` | Tier 1 (Busca Pública Indexada) | ~US\$ 0,001/query (Serper) | Fallback `ddgs` bloqueado em `strict_commercial`. Apenas sinais públicos indexados. |
| **X (Twitter)** | Serper `site:x.com` | Tier 1 (Busca Pública Indexada) | ~US\$ 0,001/query (Serper) | Zero uso de contas burner; fallback `ddgs` bloqueado em `strict_commercial`. API oficial do X (pay-per-use) avaliada apenas em tier Enterprise. |
| **Reddit** | Serper `site:reddit.com` (Pullpush desativado em `strict_commercial`) | Tier 2 (Exige contrato comercial para API direta) | ~US\$ 0,001/query via índice público | `api.pullpush.io` **desativado em modo comercial estrito** por ausência de licença comercial do Reddit para SaaS pago. |
| **Instagram** | Serper público + Apify (`apify/instagram-scraper`, opcional e limitado) | Tier 2 (Meta Graph API oficial para contas conectadas) | US\$ 0,06/alvo no Apify (cap mensal estrito) | Apify restrito a concorrentes diretos quando `allow_live_apify=True`; priorizar Meta Graph API oficial para contas conectadas do cliente. |
| **TikTok** | Serper `site:tiktok.com` | Tier 2 (Research API veda uso comercial) | ~US\$ 0,001/query via índice público | **Bug P0.1 corrigido:** removido débito fantasma de US\$ 0,06 do orçamento Apify; opera apenas em índice público sem usar Research API. |
| **Radar Vivo (Extras)** | Google Trends BR, Google Notícias RSS, Europe PMC (DOI) | Tier 1 (Feeds/APIs abertas) | Sem custo direto | Ativo 24h com zero dados sintéticos. |
