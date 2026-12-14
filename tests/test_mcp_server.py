"""Pruebas del servidor MCP sin red: la API pública se simula con respx.

Se llama a las herramientas igual que lo haría un cliente MCP (``server.call_tool``), así
se prueba también el registro, la validación de argumentos y la salida estructurada.
"""

from __future__ import annotations

import httpx
import pytest
import respx
from mcp.server.mcpserver.exceptions import ToolError

from panastatus import mcp_server
from panastatus.mcp_server import API_URL, server


def _svc(id_: str, status: str = "up", category: str = "bancos", label: str = "🏦 Bancos") -> dict:
    return {
        "id": id_,
        "name": id_.upper(),
        "category": category,
        "category_label": label,
        "url": f"https://{id_}.example",
        "status": status,
        "last_checked_at": "2026-12-14T12:00:00Z",
        "last_latency_ms": 150,
        "last_error": "timeout" if status == "down" else None,
        "ssl_days_left": 40,
        "uptime_24h": 0.98,
        "down_since": "2026-12-14T11:50:00Z" if status == "down" else None,
    }


SERVICES = [
    _svc("bac-panama"),
    _svc("css", "down", "gobierno", "🏛️ Gobierno"),
    _svc("utp", "degraded", "educacion", "🎓 Educación"),
]


async def _call(name: str, args: dict | None = None):
    result = await server.call_tool(name, args or {})
    assert not result.is_error
    data = result.structured_content
    return data.get("result", data)


async def test_expone_cuatro_herramientas_de_solo_lectura():
    tools = await server.list_tools()
    assert {t.name for t in tools} == {
        "resumen_estado",
        "listar_servicios",
        "detalle_servicio",
        "incidentes_recientes",
    }
    for t in tools:
        assert t.annotations is not None and t.annotations.read_only_hint is True
        assert t.description, f"{t.name} sin descripción: el modelo no sabría cuándo usarla"


@respx.mock
async def test_resumen_lista_solo_los_servicios_con_problemas():
    respx.get(f"{API_URL}/api/summary").mock(
        return_value=httpx.Response(
            200,
            json={
                "overall": "outage",
                "counts": {"up": 1, "degraded": 1, "down": 1, "unknown": 0},
                "last_checked_at": None,
            },
        )
    )
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(200, json=SERVICES))

    out = await _call("resumen_estado")

    assert out["general"] == "outage"
    assert [s["id"] for s in out["con_problemas"]] == ["css", "utp"]
    assert out["con_problemas"][0]["error"] == "timeout"


@respx.mock
@pytest.mark.parametrize("categoria", ["educacion", "EDUCACIÓN", "educ"])
async def test_listar_filtra_por_id_o_nombre_de_categoria(categoria):
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(200, json=SERVICES))

    out = await _call("listar_servicios", {"categoria": categoria})

    assert [s["id"] for s in out] == ["utp"]


@respx.mock
async def test_detalle_normaliza_el_id_y_trae_disponibilidad():
    route = respx.get(f"{API_URL}/api/services/bac-panama").mock(
        return_value=httpx.Response(
            200, json={**SERVICES[0], "uptime": {"7d": 0.99, "30d": 0.995, "90d": None}}
        )
    )

    out = await _call("detalle_servicio", {"service_id": "  BAC-Panama "})

    assert route.called
    assert out["disponibilidad"]["7d"] == 0.99
    assert out["dias_certificado_tls"] == 40


@respx.mock
async def test_incidentes_limita_el_tamano_y_calcula_minutos():
    route = respx.get(f"{API_URL}/api/incidents").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "id": 7,
                    "service_id": "css",
                    "service_name": "CSS",
                    "started_at": "2026-12-14T11:50:00Z",
                    "resolved_at": None,
                    "duration_seconds": 630,
                    "cause": "timeout",
                    "postmortem": None,
                }
            ],
        )
    )

    out = await _call("incidentes_recientes", {"limite": 500, "service_id": "CSS"})

    assert route.calls.last.request.url.params["limit"] == "50"
    assert route.calls.last.request.url.params["service_id"] == "css"
    assert out == [
        {
            "id": 7,
            "servicio": "CSS",
            "inicio": "2026-12-14T11:50:00Z",
            "fin": None,
            "activo": True,
            "duracion_min": 10.5,
            "causa": "timeout",
        }
    ]


@respx.mock
async def test_servicio_inexistente_da_error_claro():
    respx.get(f"{API_URL}/api/services/nope").mock(return_value=httpx.Response(404))

    with pytest.raises(ToolError, match="listar_servicios"):
        await server.call_tool("detalle_servicio", {"service_id": "nope"})


@respx.mock
async def test_api_apagada_explica_como_levantarla():
    respx.get(f"{API_URL}/api/summary").mock(side_effect=httpx.ConnectError("refused"))

    with pytest.raises(ToolError, match="docker compose up"):
        await server.call_tool("resumen_estado", {})


@respx.mock
async def test_limite_de_peticiones_se_comunica():
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(429))

    with pytest.raises(ToolError, match="60/min"):
        await server.call_tool("listar_servicios", {})


def test_url_de_la_api_configurable(monkeypatch):
    import importlib

    monkeypatch.setenv("PANASTATUS_API_URL", "https://status.example/")
    try:
        assert importlib.reload(mcp_server).API_URL == "https://status.example"
    finally:
        monkeypatch.delenv("PANASTATUS_API_URL")
        importlib.reload(mcp_server)


# --- Casos agregados tras la revisión del agente Revisor (docs/revisiones/) ---


@respx.mock
@pytest.mark.parametrize("malo", ["../incidents", "../../health", "bac/latency", "bac?x=1", "a"])
async def test_id_invalido_no_llega_a_otras_rutas(malo):
    api = respx.get(url__startswith=API_URL).mock(return_value=httpx.Response(200, json={}))

    with pytest.raises(ToolError, match="no es un id de servicio válido"):
        await server.call_tool("detalle_servicio", {"service_id": malo})
    with pytest.raises(ToolError, match="no es un id de servicio válido"):
        await server.call_tool("incidentes_recientes", {"service_id": malo})
    assert not api.called


@respx.mock
async def test_error_5xx_generico():
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(503))

    with pytest.raises(ToolError, match="503"):
        await server.call_tool("listar_servicios", {})


@respx.mock
async def test_respuesta_que_no_es_json_o_cambio_de_campos():
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(200, text="<html>"))
    with pytest.raises(ToolError, match="Respuesta inesperada"):
        await server.call_tool("listar_servicios", {})

    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(200, json=[{"id": "x"}]))
    with pytest.raises(ToolError, match="Respuesta inesperada"):
        await server.call_tool("listar_servicios", {})


@respx.mock
async def test_404_fuera_de_detalle_apunta_a_la_configuracion():
    respx.get(f"{API_URL}/api/summary").mock(return_value=httpx.Response(404))

    with pytest.raises(ToolError, match="PANASTATUS_API_URL"):
        await server.call_tool("resumen_estado", {})


@respx.mock
@pytest.mark.parametrize("limite", [0, -5])
async def test_limite_bajo_sube_a_uno(limite):
    route = respx.get(f"{API_URL}/api/incidents").mock(return_value=httpx.Response(200, json=[]))

    assert await _call("incidentes_recientes", {"limite": limite}) == []
    assert route.calls.last.request.url.params["limit"] == "1"


@respx.mock
async def test_categoria_sin_coincidencias_y_unknown_no_es_problema():
    services = [*SERVICES, _svc("nuevo", "unknown")]
    respx.get(f"{API_URL}/api/services").mock(return_value=httpx.Response(200, json=services))
    respx.get(f"{API_URL}/api/summary").mock(
        return_value=httpx.Response(
            200, json={"overall": "outage", "counts": {}, "last_checked_at": None}
        )
    )

    assert await _call("listar_servicios", {"categoria": "no-existe"}) == []
    resumen = await _call("resumen_estado")
    assert "nuevo" not in [s["id"] for s in resumen["con_problemas"]]
