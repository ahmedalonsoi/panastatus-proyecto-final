# API: contratos REST y MCP

La documentación interactiva siempre actualizada está en **`/api/docs`** (Swagger,
generada por FastAPI desde los modelos Pydantic de `src/panastatus/api.py`).

## 1. API REST (pública, solo lectura)

- Base local: `http://localhost:8080`. Caddy enruta `/api/*` y `/health` al contenedor `api`.
- Formato: JSON; fechas en ISO 8601 UTC; disponibilidad como fracción de 0 a 1.
- **Límite: 60 peticiones por minuto por IP** → `429 Too Many Requests` (`/health` está exento).
- Sin autenticación porque todo lo que expone es público. No hay métodos de escritura.

| Método y ruta | Parámetros | Devuelve |
|---|---|---|
| `GET /health` | — | `200 {"status":"ok","version":"0.1.0"}` si la API y la base responden; `503` si la base no |
| `GET /api/about` | — | Contacto y *User-Agent* del bot (lo usa la página `/bot/`) |
| `GET /api/summary` | — | Banner general: `overall` (`operational` / `degraded` / `outage`), conteo por estado y última revisión |
| `GET /api/services` | — | Todos los servicios activos con su estado, en el orden de `config/services.yaml` |
| `GET /api/services/{id}` | `id` | Lo anterior + disponibilidad `7d`, `30d` y `90d`; `404` si no existe |
| `GET /api/services/{id}/latency` | `hours` (1–168, defecto 24) | Latencia promedio y máxima y fallas en tramos de 15 min |
| `GET /api/uptime/daily` | `days` (1–90, defecto 90) | Barra diaria de todos los servicios en una sola petición |
| `GET /api/incidents` | `limit` (1–200, defecto 30), `service_id` | Incidentes recientes con duración, causa y post-mortem aprobado |

Parámetros fuera de rango → `422`. Ejemplo de un servicio (`ServiceOut`):

```json
{
  "id": "utp-ecampus",
  "name": "UTP eCampus (Moodle)",
  "category": "educacion",
  "category_label": "🎓 Educación",
  "url": "https://ecampus.utp.ac.pa/moodle/",
  "status": "up",
  "last_checked_at": "2026-12-14T05:50:14Z",
  "last_latency_ms": 412,
  "last_error": null,
  "ssl_days_left": 63,
  "uptime_24h": 0.998,
  "down_since": null
}
```

Estados de un servicio: `up` (operativo), `degraded` (lento), `down` (caído confirmado),
`unknown` (sin datos o pausado).

## 2. Servidor MCP (para asistentes de IA)

[Model Context Protocol](https://modelcontextprotocol.io/) permite que un asistente de IA
use PanaStatus como herramienta. Decisión: [ADR-0010](../adr/0010-servidor-mcp-de-solo-lectura.md).

- Código: `src/panastatus/mcp_server.py` (SDK oficial `mcp` 2.x).
- Arranque: `uv run panastatus-mcp` (transporte **stdio**; no abre puertos).
- Configuración: `PANASTATUS_API_URL` (por defecto `http://localhost:8080`).
- Registro en Claude Code: `.mcp.json` en la raíz del repositorio.
- Todas las herramientas son **solo lectura** (`read_only_hint=True`) y usan la API REST.

| Herramienta | Argumentos | Devuelve |
|---|---|---|
| `resumen_estado` | — | Estado general, conteo y lista de servicios caídos o lentos |
| `listar_servicios` | `categoria` (opcional: id o nombre, sin importar mayúsculas) | Servicios con estado, latencia, disponibilidad 24 h y error |
| `detalle_servicio` | `service_id` | Lo anterior + URL, días del certificado TLS y disponibilidad 7/30/90 días |
| `incidentes_recientes` | `limite` (se ajusta a 1–50, defecto 10), `service_id` (opcional) | Incidentes con inicio, fin, si sigue activo, duración en minutos y causa |

Errores (se devuelven como `ToolError` con un mensaje que el modelo puede explicar):

| Situación | Mensaje |
|---|---|
| `service_id` con formato inválido (por ejemplo `../incidents`) | "no es un id de servicio válido…"; **no se hace ninguna petición** |
| Servicio inexistente | "No existe el servicio '…'. Usa listar_servicios…" |
| API apagada | "No se pudo contactar la API… ¿Está corriendo `docker compose up`?" |
| Límite de peticiones | "La API limitó las peticiones (60/min)…" |
| Respuesta con otra forma | "Respuesta inesperada de la API…" |

Ejemplo de uso desde Claude Code, con el sistema levantado:

> **Usuario:** ¿Hay algún servicio de educación con problemas?
> **Claude:** *(llama a `listar_servicios` con `categoria="educacion"`)* Los 12 servicios
> de educación están operativos; el más lento ahora es…
