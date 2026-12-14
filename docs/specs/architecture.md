# Arquitectura: original y final

Detalle técnico completo (recorrido de una revisión, máquina de estados, modos de
falla): [docs/arquitectura.md](../arquitectura.md). Razones de cada decisión:
[ADR](../adr/README.md).

## 1. Arquitectura de alto nivel original (propuesta, 23-nov-2026)

La que se envió al profesor: un *checker* central alimenta la web, el bot y los
reportes, todo con un `docker compose up`, desplegado en Oracle Cloud.

```mermaid
flowchart LR
    sites["Servicios web<br/>bancos, gobierno, UTP"]
    checker["Checker<br/>Python async + httpx"]
    alerts["Motor de alertas<br/>2 fallas seguidas = caída"]
    db[("PostgreSQL<br/>+ TimescaleDB")]
    api["API FastAPI<br/>solo lectura, /health"]
    web["Página pública<br/>estado e historial"]
    bot["Bot de Telegram<br/>suscripciones y comandos"]
    subs(("Suscriptores"))
    pbi["Power BI<br/>reporte mensual"]
    obs["Observabilidad interna<br/>OpenTelemetry → Alloy → Prometheus + Loki → Grafana"]
    cloud["Oracle Cloud (OpenTofu)"]

    checker -->|HTTP + SSL| sites
    checker -->|resultado| alerts -->|cambio de estado| bot -->|mensaje| subs
    checker -->|guarda cada revisión| db
    db -->|lee resúmenes| api -->|JSON| web
    db -->|consulta| pbi
    api -.->|métricas, logs y trazas| obs
    cloud -.- checker
```

## 2. Arquitectura final (14-dic-2026)

```mermaid
flowchart LR
    subgraph Usuarios
        v(("Visitante web"))
        tgu(("Usuario de Telegram"))
        ai(("Asistente de IA<br/>Claude Code / Desktop"))
    end

    subgraph Compose["Docker Compose (local)"]
        web["web: Caddy + Next.js estático<br/>proxy /api · cabeceras de seguridad"]
        api["api<br/>FastAPI · 60 req/min"]
        worker["worker<br/>asyncio · máquina de estados"]
        bot["bot<br/>python-telegram-bot"]
        migrate["migrate<br/>migraciones SQL"]
        db[("PostgreSQL 17<br/>+ TimescaleDB")]
        subgraph Obs["Observabilidad"]
            alloy["Alloy"] --> prom[("Prometheus")] & loki[("Loki")]
            graf["Grafana<br/>dashboard + alertas"]
        end
    end

    mcp["Servidor MCP<br/>stdio · solo lectura"]
    sites(("Sitios monitoreados<br/>28 activos"))
    tg(("API de Telegram"))
    claude(("API de Claude"))
    pbi["Power BI<br/>rol powerbi_reader"]

    v --> web -->|/api| api --> db
    ai --> mcp -->|HTTP GET /api| web
    worker -->|GET cada 3–5 min| sites
    worker --> db
    worker -->|avisos| tg --> tgu
    tgu --> tg --> bot --> db
    worker -->|borrador de post-mortem| claude
    migrate --> db
    db -->|esquema reporting| pbi
    api & worker & bot -->|OTLP: métricas| alloy
    Compose -.->|stdout de los contenedores: logs| alloy
    prom & loki --> graf -->|alertas internas| tg
```

## 3. Qué cambió y por qué

| Cambio | Original | Final | Motivo |
|---|---|---|---|
| **Servidor MCP** | No existía | `src/panastatus/mcp_server.py` | Requisito del curso: integrar IA con MCP. Permite que un asistente consulte el estado real ([ADR-0010](../adr/0010-servidor-mcp-de-solo-lectura.md)) |
| Procesos | "Checker" y "motor de alertas" como piezas | `worker` (revisa + máquina de estados + avisos), `api` y `bot` separados | Un fallo del bot o la API no detiene el monitoreo ([ADR-0004](../adr/0004-un-proceso-por-responsabilidad.md)) |
| Página | Next.js **o** Astro | Next.js exportado estático, servido por Caddy | Sin servidor Node en producción ([ADR-0005](../adr/0005-frontend-estatico-servido-por-caddy.md)) |
| Migraciones | No contempladas | Servicio `migrate` que corre antes que todo | Esquema versionado e idempotente (CI lo prueba dos veces) |
| Nube | Oracle Cloud con OpenTofu | **Local con Docker Compose**; OpenTofu listo para después | Decisión humana: sin acceso a la cuenta de Oracle; el código de infraestructura se conserva |
| Categorías | Bancos, gobierno, educación, globales | Igual, y Educación ampliada con portales UTP y 7 universidades activas (una más pausada) | Pedido del director del proyecto |
| Power BI | Consulta directa a la base | Esquema `reporting` y rol sin acceso a suscriptores | Privacidad por diseño |
