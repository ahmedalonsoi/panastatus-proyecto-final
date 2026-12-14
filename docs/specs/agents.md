# Equipo de agentes de IA

**Pregunta del curso:** ¿cómo usar IA con multiagentes para acelerar el ciclo completo de
desarrollo sin sacrificar calidad?

**Respuesta de este proyecto:** cada agente tiene **un rol acotado**, trabaja en **su
propia rama**, y **nada llega a `main` sin pasar por CI, por el agente Revisor y por la
aprobación del director humano**. La IA acelera; las pruebas, la revisión y el humano
protegen la calidad.

## Roles

| Rol | Quién | Responsabilidad | Puede | No puede |
|---|---|---|---|---|
| **Director del proyecto** | Ahmed Alonso (humano) | Define el problema, prioriza el backlog, decide entre alternativas, aprueba y une los PR | Todo | — |
| **Arquitecto** | Agente (Claude Code) | Propone arquitectura y ADR; revisa que specs y código coincidan | Leer el código, escribir `docs/` | Cambiar código de producción |
| **Desarrollador** | Agente (Claude Code, agente principal) | Implementa historias en ramas `feat/*` / `fix/*` con sus pruebas | Escribir código, pruebas y commits en su rama | Unir a `main`, publicar, tocar secretos |
| **Revisor** | Subagente (Claude Code) | Revisa el diff de cada PR: correctitud, seguridad, pruebas, documentación | Leer, ejecutar pruebas, hacer GET a la API local | Modificar archivos |
| **QA** | Subagente (Claude Code) | Verifica los criterios de aceptación contra el sistema levantado | Ejecutar pruebas y consultar la API y el MCP | Modificar código de producción |
| **Documentador** | Agente (Claude Code) | Mantiene README, specs, CHANGELOG y el AI log al día | Escribir documentación | Cambiar comportamiento |

Las definiciones ejecutables de cada rol están en [`.claude/agents/`](../../.claude/agents/):
Claude Code las carga como subagentes con sus propias instrucciones y herramientas.

## Flujo de trabajo

```mermaid
flowchart LR
    D(("Director<br/>humano")) -->|historia del backlog| A["Arquitecto<br/>diseño / ADR"]
    A --> Dev["Desarrollador<br/>rama feat/*"]
    Dev -->|commits + pruebas| CI{"CI<br/>Ruff · mypy · pytest<br/>Vitest · gitleaks"}
    CI -->|verde| R["Revisor<br/>reporte de hallazgos"]
    R -->|cambios pedidos| Dev
    R -->|aprobado| QA["QA<br/>criterios de aceptación"]
    QA --> Doc["Documentador<br/>specs · CHANGELOG · AI log"]
    Doc --> PR["Pull request"]
    PR -->|aprueba y une| D
```

## Modalidad multiagente

- **Orquestador + subagentes:** el agente principal de Claude Code (Desarrollador)
  delega tareas a subagentes con un rol y contexto propios (Revisor, QA). Cada subagente
  arranca "en frío", solo con su rol y la tarea, lo que da una **segunda opinión
  independiente** de quien escribió el código.
- **En paralelo:** mientras el Revisor revisaba `feat/mcp-server`, el agente principal
  escribía las specs en otra rama (un `git worktree` separado para no pisarse).
- **Humano en el bucle:** el director decide lo que la IA no debe decidir sola (alcance,
  nube, privacidad, publicar) y aprueba cada PR.

## Modelos y herramientas

| Dónde | Modelo / herramienta | Nube o local |
|---|---|---|
| Desarrollo (todos los agentes) | Claude Code con Claude Opus | Nube (Anthropic) |
| Dentro del producto: post-mortems | API de Claude (SDK `anthropic`) | Nube |
| Integración de IA con el producto | **Servidor MCP propio** (`panastatus-mcp`) | Local (stdio) |
| Calidad automática | Ruff, mypy, pytest, Vitest, gitleaks, Trivy en GitHub Actions | Nube (CI) |

## MCP

- **PanaStatus como servidor MCP:** `src/panastatus/mcp_server.py` expone el estado de
  los servicios como herramientas de solo lectura ([api.md](api.md#2-servidor-mcp-para-asistentes-de-ia)).
- **Claude Code como cliente MCP:** `.mcp.json` registra ese servidor; durante el
  desarrollo y la demo el agente consulta el estado real con él.

## Skills y archivos Markdown de contexto

| Archivo | Para qué |
|---|---|
| `CLAUDE.md` | Contexto permanente del proyecto para los agentes: plan, convenciones, estado |
| `.claude/agents/*.md` | Definición de cada rol (instrucciones, herramientas permitidas) |
| `.claude/skills/agregar-servicio/` | Cómo agregar un servicio a monitorear cumpliendo las reglas de monitoreo responsable |
| `.claude/skills/revisar-pr/` | Lista de verificación que sigue el Revisor |
| `.claude/skills/registrar-ai-log/` | Cómo registrar una entrada en el AI Development Log |
| `docs/specs/*.md` | La especificación que los agentes deben respetar |
| `docs/adr/*.md` | Decisiones ya tomadas que los agentes no deben contradecir sin un ADR nuevo |

## Commits identificables

Cada commit dice **quién lo hizo**:

| Tipo | Cómo se identifica | Ejemplo |
|---|---|---|
| **Agente** | *Trailer* `Co-Authored-By: Claude …` y `Agente: <rol>` | `feat(mcp): servidor MCP…` · `Agente: desarrollador` |
| **Agente revisado** | Además, `Revisado-por: agente revisor` | `fix(mcp): validar ids…` |
| **Humano** | Sin *trailer* de IA: los *merges*. Hasta el 25-nov, `Merge branch '…'` local; desde `feat/mcp-server`, el *merge* del PR en GitHub | `Merge pull request #26 from ahmedalonsoi/feat/mcp-server` (unido por el director el 14-dic) |

Ver todos los commits con participación de agentes:

```bash
git log --grep "Co-Authored-By: Claude" --oneline
git log --grep "Agente:" --format="%h %s%n   %(trailers:key=Agente,valueonly)"
```
