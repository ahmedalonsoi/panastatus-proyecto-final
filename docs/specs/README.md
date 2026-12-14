# Specs de PanaStatus

Especificación del producto: **qué** resuelve, **cómo** está construido, **qué reglas**
cumple y **cómo se comprueba** que funciona. Es la referencia para cualquier persona (o
agente de IA) que vaya a cambiar el sistema: si el código y una spec no coinciden, es un
error de alguno de los dos y se corrige en el mismo PR.

| Spec | Responde a |
|---|---|
| [outcome.md](outcome.md) | ¿Qué problema resuelve, para quién y cómo se mide el éxito? |
| [architecture.md](architecture.md) | ¿Cómo está construido? Arquitectura **original** (propuesta) y **final**, y qué cambió |
| [business-rules.md](business-rules.md) | ¿Qué reglas cumple siempre? (caídas, lentitud, avisos, privacidad, monitoreo responsable) |
| [api.md](api.md) | Contratos de la API REST y del servidor MCP |
| [data-model.md](data-model.md) | Tablas, relaciones, retención y privacidad de los datos |
| [acceptance-criteria.md](acceptance-criteria.md) | Historias de usuario con criterios *Dado / Cuando / Entonces* y la prueba que los verifica |
| [backlog.md](backlog.md) | Épicas e historias (issues), su estado y prioridad |
| [agents.md](agents.md) | Equipo de agentes de IA: roles, flujo de trabajo, MCP y skills |
| [ai-log.md](ai-log.md) | **AI Development Log**: qué se pidió a la IA, qué devolvió y qué decidió el humano |

Documentos relacionados: [ADR](../adr/README.md) (por qué de cada decisión),
[arquitectura detallada](../arquitectura.md), [SLO](../slo.md),
[runbook](../operacion.md) y [CHANGELOG](../../CHANGELOG.md).

## Correspondencia con los entregables del curso

| Entregable | Dónde está |
|---|---|
| Repositorio Git con uso de ramas | Ramas `feat/*`, `fix/*`, `docs/*`, `chore/*` unidas con *merge* (`git log --graph`) |
| Issues | [backlog.md](backlog.md) y los issues del repositorio en GitHub |
| Commits identificables (humano / agente) | Convención en [agents.md](agents.md#commits-identificables) |
| PRs (humano y/o agente) | Pull requests del repositorio; plantilla en `.github/pull_request_template.md` |
| Pruebas automatizadas y unitarias | `tests/` (Python), `frontend/src/**/*.test.ts` (Vitest), CI en `.github/workflows/ci.yml` |
| Historial de cambios | [CHANGELOG.md](../../CHANGELOG.md) y el historial de Git |
| Modelo de datos | [data-model.md](data-model.md) |
| Diagrama de arquitectura (final) | [architecture.md](architecture.md) |
| README | [README.md](../../README.md) |
| AI Development Log | [ai-log.md](ai-log.md) |
| Specs | Esta carpeta |
