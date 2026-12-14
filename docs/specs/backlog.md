# Backlog

Cada fila es un **issue** del repositorio. Prioridad: **P1** = producto mínimo, **P2** =
lo hace destacar, **P3** = mejora futura. Estado: ✅ hecho · 🔄 en curso · ⬜ pendiente.

## Ciclo seguido

| Fase | Qué se hizo | Evidencia |
|---|---|---|
| Idea y descubrimiento | Problema: "¿es mi internet o el servicio?"; revisión de servicios públicos de Panamá y sus portales | [outcome.md](outcome.md), propuesta enviada al profesor (23-nov) |
| Requerimientos y backlog | Historias de usuario y criterios de aceptación | Este archivo y [acceptance-criteria.md](acceptance-criteria.md) |
| UX/UI | Banner en 5 segundos, estado con color + texto, móvil y modo oscuro | `frontend/`, capturas en `docs/img/` |
| Arquitectura | Diagrama de alto nivel y 10 ADR | [architecture.md](architecture.md), `docs/adr/` |
| Desarrollo | Ramas por funcionalidad, commits convencionales | Historial de Git |
| Code review | Agente Revisor + aprobación del director en cada PR | `docs/revisiones/`, PRs |
| Testing | Unitarias, integración con base real, Vitest, CI | `tests/`, `.github/workflows/ci.yml` |
| Deployment | Docker Compose local; CI/CD y OpenTofu listos para la nube | `docker-compose.yml`, `deploy/`, `infra/` |
| Feedback y mejoras | Falsos positivos, orden de categorías, revisión del MCP | [ai-log.md](ai-log.md), CHANGELOG |

## Épica 1: Monitoreo (P1)

| Issue | Historia | Prioridad | Estado | Rama |
|---|---|---|---|---|
| #1 | Revisar cada servicio cada 1–5 min (HTTP, latencia, TLS) | P1 | ✅ | `main` (fase 1) |
| #2 | Confirmar caídas con 2 fallas y abrir/cerrar incidentes (HU-2) | P1 | ✅ | `main` (fase 1) |
| #3 | Guardar el historial como serie de tiempo (TimescaleDB) | P1 | ✅ | `main` (fase 1) |
| #4 | Categoría Educación con portales UTP y otras universidades | P1 | ✅ | `feat/educacion` |
| #5 | Cerrar el incidente al pausar un servicio | P1 | ✅ | `feat/rediseno-ui` (3a91b02) |

## Épica 2: Página y API (P1)

| Issue | Historia | Prioridad | Estado | Rama |
|---|---|---|---|---|
| #6 | Página de estado con banner, categorías y barra de 90 días (HU-1) | P1 | ✅ | `feat/frontend-nextjs` |
| #7 | API REST de solo lectura con límite de peticiones | P1 | ✅ | `main` (fase 2) |
| #8 | Rediseño de la interfaz (móvil, modo oscuro, accesibilidad) | P2 | ✅ | `feat/rediseno-ui` |
| #9 | Respetar el orden de `services.yaml` en la API | P1 | ✅ | `feat/rediseno-ui` (3a91b02) |

## Épica 3: Avisos (P1)

| Issue | Historia | Prioridad | Estado | Rama |
|---|---|---|---|---|
| #10 | Bot de Telegram con suscripciones, `/estado`, `/silencio`, `/stop` (HU-3) | P1 | ✅ | `main` (fase 2) |
| #11 | Reintentos ante 429 y errores de red; limpiar usuarios que bloquean | P1 | ✅ | `main` |

## Épica 4: IA (P2)

| Issue | Historia | Prioridad | Estado | Rama |
|---|---|---|---|---|
| #12 | Borradores de post-mortem con Claude y aprobación humana (HU-4) | P2 | ✅ | `feat/postmortems` |
| #13 | **Servidor MCP** para consultar el estado desde un asistente de IA (HU-5) | P2 | ✅ PR #26 | `feat/mcp-server` |
| #14 | Equipo de agentes con roles, skills y AI Development Log | P2 | ✅ PR #27, #28 | `chore/agentes-ia`, `docs/specs` |

## Épica 5: Calidad, operación y entrega (P1–P2)

| Issue | Historia | Prioridad | Estado | Rama |
|---|---|---|---|---|
| #15 | Observabilidad: OpenTelemetry, Prometheus, Loki, Grafana y alertas | P2 | ✅ | `feat/observability` |
| #15b | Capa de reportes para Power BI e infraestructura como código | P2 | ✅ | `feat/reporting`, `feat/infra-oracle` |
| #16 | CI: Ruff, mypy, pytest, integración, Vitest, gitleaks | P1 | ✅ | `chore/calidad` |
| #17 | CD con Trivy, imágenes multi-arquitectura y *rollback* | P2 | ✅ | `feat/deploy`, `fix/ci-trivy` |
| #18 | Specs del producto | P1 | ✅ PR #27 | `docs/specs` |

## Pendiente (P3)

| Issue | Historia |
|---|---|
| #19 | Despliegue público (nube + dominio) |
| #20 | Revisar desde varias regiones y confirmar caídas por votación |
| #21 | Página por servicio con su historial completo |
| #22 | CSP con *hashes* (sin `'unsafe-inline'`) |
| #23 | Pruebas faltantes: `subscribers_for` excluye silenciados; worker exige `MONITOR_CONTACT` |
| #24 | Activar compresión nativa de TimescaleDB en `checks` |
| #25 | Bajar bancos y gobierno a 60–90 s para cumplir el aviso en < 3 min (hoy ~3–6 min) |
