# Verificación de specs contra el código: agente Arquitecto

- **Revisor:** subagente *Arquitecto* (definición en `.claude/agents/arquitecto.md`)
- **Alcance:** `docs/specs/` (architecture, business-rules, api, data-model, outcome, agents, backlog)
- **Resultado:** 15 discrepancias; todas corregidas en `docs/specs` (rama `docs/specs`)

| # | Spec | Discrepancia | Acción |
|---|---|---|---|
| 1 | outcome.md | La meta "aviso en < 3 min" usaba intervalos de 60–90 s; los reales son 180 s (≈ 3–6 min) | Meta marcada como **no cumplida**; backlog #25 |
| 2 | business-rules.md BR-5.3 | Quien exige `MONITOR_CONTACT` es `worker.py`, no solo `config.py` | Corregido |
| 3 | data-model.md | Latencia, 24 h y `fact_latency_hourly` leen `checks`, no `checks_daily` | Corregido |
| 4 | business-rules.md BR-3.3 | Son 3 **intentos** en total (el 429 cuenta), no 3 reintentos | Corregido |
| 5 | api.md | `/api/about` devuelve contacto y User-Agent, no versión y enlaces | Corregido |
| 6 | architecture.md | Caddy y Next.js son un solo servicio (`web`) | Diagrama corregido |
| 7 | architecture.md | Por OTLP solo van métricas; los logs llegan por stdout de los contenedores | Diagrama corregido |
| 8 | business-rules.md BR-4.3 | La prueba solo cubre el formato de los botones | Marcado como manual |
| 9 | business-rules.md BR-4.1 | Faltaba la condición `ANTHROPIC_API_KEY` | Agregado |
| 10 | business-rules.md BR-1.2 | El certificado inválido no tiene prueba | Indicado |
| 11 | business-rules.md BR-6.2 | Solo se prueba `hours` fuera de rango | Indicado |
| 12 | data-model.md | Volumen real ≈ 11 500 filas/día | Corregido |
| 13 | agents.md | Los merges hasta el 25-nov fueron locales, no de PR | Aclarado |
| 14 | outcome.md | Trivy corre en el CD, no en cada PR | Corregido |
| 15 | varias | `limite` se ajusta (no se rechaza), 3–5 min reales, 7 universidades activas + 1 pausada, validación en `config.py` y no en SQL, ramas faltantes en el backlog | Corregido |

Verificado como correcto por el agente: valores de las reglas (15 s, 3 000 ms, 2 fallas,
1–72 h, 60/min, 15 min, 180 días), contratos de la API y del MCP, columnas del modelo de
datos, 29/28 servicios, 10 ADR, skills y trailers de commits.
