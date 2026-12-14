# ADR-0010: Servidor MCP de solo lectura sobre la API pública

- **Estado:** Aceptado
- **Fecha:** 2026-12

## Contexto

Queremos que asistentes de IA (Claude Code, Claude Desktop u otro cliente) respondan
preguntas sobre el estado de los servicios con datos reales de PanaStatus. Sin una
fuente de verdad, un modelo responde "de memoria" y puede inventar que un servicio está
caído o no. El estándar para conectar herramientas y datos a un modelo es **MCP**
(Model Context Protocol).

## Decisión

- Un servidor MCP en Python (`src/panastatus/mcp_server.py`, SDK oficial `mcp` 2.x)
  con cuatro herramientas: `resumen_estado`, `listar_servicios`, `detalle_servicio` e
  `incidentes_recientes`.
- **Consulta la API pública**, no la base de datos: hereda el límite de 60 peticiones
  por minuto y es imposible que exponga datos privados (suscriptores del bot).
- Todas las herramientas se marcan `read_only_hint=True`: no cambian nada.
- Los `service_id` se validan con el patrón de `config/services.yaml` antes de armar la
  URL, para que no se pueda llegar a otras rutas de la API.
- Transporte **stdio**: el cliente lo lanza como subproceso; no abre ningún puerto.
- Errores con `ToolError` y mensajes accionables ("¿Está corriendo docker compose up?")
  para que el modelo explique el problema en vez de inventar una respuesta.
- `.mcp.json` en la raíz registra el servidor para Claude Code en este repositorio.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Conectar el MCP directo a PostgreSQL | Más superficie de riesgo (credenciales, datos de suscriptores) y duplica la lógica de la API. |
| Pegar el JSON de la API en el prompt | Manual, se desactualiza y gasta contexto. |
| Transporte HTTP (streamable-http) | Abre un puerto y exige autenticación; innecesario para uso local. |

## Consecuencias

- Cualquier cliente MCP puede usar PanaStatus como herramienta sin código extra.
- Si la API cambia sus campos, el MCP debe actualizarse: lo cubren las pruebas de
  `tests/test_mcp_server.py` (22 casos con la API simulada, incluidos ids maliciosos
  como `../incidents`).
