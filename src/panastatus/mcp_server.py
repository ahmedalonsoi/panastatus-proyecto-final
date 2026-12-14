"""Servidor MCP de PanaStatus: el estado de los servicios como herramientas para IA.

Permite que un asistente de IA (Claude Code, Claude Desktop o cualquier cliente MCP)
responda preguntas como "¿está caído el BAC?" o "¿qué incidentes hubo hoy?" con datos
reales, en vez de inventarlos.

Decisiones (ver docs/specs/architecture.md y ADR-0010):
- Solo lectura: consulta la API pública (/api/...), nunca la base de datos. Así el MCP
  hereda los límites de peticiones y no puede ver datos privados (suscriptores).
- Transporte stdio: el cliente lo lanza como subproceso local; no abre puertos.
- Errores claros (ToolError) para que el modelo explique el problema en vez de inventar.

Uso:
    uv run panastatus-mcp                         # API en http://localhost:8080
    PANASTATUS_API_URL=https://... uv run panastatus-mcp
"""

from __future__ import annotations

import os
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

API_URL = os.environ.get("PANASTATUS_API_URL", "http://localhost:8080").rstrip("/")
TIMEOUT = httpx.Timeout(10.0)

# Todas las herramientas solo leen datos públicos: el cliente puede llamarlas sin pedir
# confirmación al usuario.
READ_ONLY = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)

server: MCPServer = MCPServer(
    name="panastatus",
    title="PanaStatus",
    instructions=(
        "Estado en tiempo real de servicios web de Panamá (bancos, gobierno, educación, "
        "servicios globales) medido por PanaStatus. Usa estas herramientas antes de "
        "afirmar si un servicio está caído. Estados de un servicio: up (operativo), "
        "degraded (lento), down (caído) y unknown (sin datos o pausado). Estado general: "
        "operational, degraded u outage."
    ),
)


async def _get(path: str, params: dict[str, Any] | None = None) -> Any:
    """GET a la API pública con errores traducidos a mensajes útiles para el modelo."""
    try:
        async with httpx.AsyncClient(base_url=API_URL, timeout=TIMEOUT) as client:
            resp = await client.get(path, params=params)
    except httpx.HTTPError as exc:
        raise ToolError(
            f"No se pudo contactar la API de PanaStatus en {API_URL} ({type(exc).__name__}). "
            "¿Está corriendo `docker compose up`?"
        ) from exc
    if resp.status_code == 404:
        raise ToolError("No existe un servicio con ese id. Usa listar_servicios para ver los ids.")
    if resp.status_code == 429:
        raise ToolError("La API limitó las peticiones (60/min). Intenta en un minuto.")
    if resp.is_error:
        raise ToolError(f"La API respondió {resp.status_code}.")
    return resp.json()


def _brief(s: dict[str, Any]) -> dict[str, Any]:
    """Lo esencial de un servicio, para no gastar contexto del modelo."""
    return {
        "id": s["id"],
        "nombre": s["name"],
        "categoria": s["category_label"],
        "estado": s["status"],
        "latencia_ms": s["last_latency_ms"],
        "disponibilidad_24h": s["uptime_24h"],
        "error": s["last_error"],
        "caido_desde": s["down_since"],
    }


@server.tool(annotations=READ_ONLY)
async def resumen_estado() -> dict[str, Any]:
    """Estado general: cuántos servicios están operativos, lentos o caídos, y cuáles fallan."""
    summary = await _get("/api/summary")
    services = await _get("/api/services")
    problemas = [_brief(s) for s in services if s["status"] in ("down", "degraded")]
    return {
        "general": summary["overall"],
        "conteo": summary["counts"],
        "ultima_revision": summary["last_checked_at"],
        "con_problemas": problemas,
    }


@server.tool(annotations=READ_ONLY)
async def listar_servicios(categoria: str | None = None) -> list[dict[str, Any]]:
    """Lista los servicios monitoreados con su estado actual.

    Args:
        categoria: filtra por categoría (por ejemplo "bancos", "gobierno", "educacion").
            Acepta el id o el nombre visible, sin importar mayúsculas.
    """
    services = await _get("/api/services")
    if categoria:
        wanted = categoria.strip().lower()
        services = [
            s
            for s in services
            if s["category"].lower() == wanted or wanted in s["category_label"].lower()
        ]
    return [_brief(s) for s in services]


@server.tool(annotations=READ_ONLY)
async def detalle_servicio(service_id: str) -> dict[str, Any]:
    """Detalle de un servicio: estado, latencia, certificado TLS y disponibilidad 7/30/90 días.

    Args:
        service_id: id del servicio (por ejemplo "bac", "utp", "css"). Ver listar_servicios.
    """
    s = await _get(f"/api/services/{service_id.strip().lower()}")
    return {
        **_brief(s),
        "url": s["url"],
        "dias_certificado_tls": s["ssl_days_left"],
        "disponibilidad": s["uptime"],
        "ultima_revision": s["last_checked_at"],
    }


@server.tool(annotations=READ_ONLY)
async def incidentes_recientes(
    limite: int = 10, service_id: str | None = None
) -> list[dict[str, Any]]:
    """Incidentes (caídas confirmadas) más recientes, con duración y causa.

    Args:
        limite: cuántos devolver (1 a 50).
        service_id: si se indica, solo los de ese servicio.
    """
    params: dict[str, Any] = {"limit": max(1, min(limite, 50))}
    if service_id:
        params["service_id"] = service_id.strip().lower()
    rows = await _get("/api/incidents", params)
    return [
        {
            "id": r["id"],
            "servicio": r["service_name"],
            "inicio": r["started_at"],
            "fin": r["resolved_at"],
            "activo": r["resolved_at"] is None,
            "duracion_min": round(r["duration_seconds"] / 60, 1),
            "causa": r["cause"],
        }
        for r in rows
    ]


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
