# Revisión de código: `feat/mcp-server`

- **Revisor:** agente *Revisor* (Claude Code, subagente; definición en `.claude/agents/revisor.md`)
- **Autor:** agente *Desarrollador* (Claude Code)
- **Decisión final:** director del proyecto (humano), al aprobar el PR
- **Veredicto del revisor:** APROBAR CON CAMBIOS
- **Cómo revisó:** leyó el diff contra `main`, comparó los campos con los modelos de
  `api.py`, ejecutó las pruebas y probó ids maliciosos contra la API real (solo GET).

| # | Severidad | Hallazgo | Acción |
|---|---|---|---|
| 1 | Media | `service_id` entraba sin validar en la URL: `../incidents`, `../../health` o `bac/latency` llegaban a otras rutas de la API (verificado contra la API real). | **Aceptado.** Validación con el patrón de `config.py`; prueba con 5 ids maliciosos. |
| 2 | Baja | JSON inválido o cambio de campos daban un error opaco. | **Aceptado.** `_expected_shape()` lo traduce a `ToolError`. |
| 3 | Baja | El mensaje de 404 asumía siempre "servicio inexistente". | **Aceptado.** Mensaje específico solo en `detalle_servicio`. |
| 4 | Baja | El ejemplo `bac` del docstring no existe (el id real es `bac-panama`). | **Aceptado.** |
| 5 | Baja | Un id mal escrito en `incidentes_recientes` devuelve `[]` y parece "sin incidentes". | **Aceptado parcialmente.** El formato se valida y el docstring lo advierte; no se hace una petición extra para comprobar existencia. |
| 6 | Nit | El docstring citaba un documento inexistente. | **Aceptado.** |
| 7 | Nit | `resumen_estado` hace 2 GET seguidos. | **Rechazado.** Gasta 2 de 60 peticiones/min; paralelizar no aporta en uso local. |
| 8 | Media | Faltaban pruebas (ids maliciosos, 5xx, JSON inválido, límite bajo, categoría vacía, `unknown`). | **Aceptado.** De 11 a 22 pruebas. |
