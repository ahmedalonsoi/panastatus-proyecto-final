# QA de criterios de aceptación: agente QA

- **Revisor:** subagente *QA* (definición en `.claude/agents/qa.md`)
- **Base:** rama de integración con `feat/mcp-server`, `docs/specs` y `chore/agentes-ia`
- **Suite:** 73 pruebas unitarias en verde · Ruff sin errores · mypy sin errores en 14 archivos.
  Las 6 de integración las ejecuta CI (no hay base de pruebas local).
- **Las 22 pruebas citadas en los criterios existen con su nombre exacto.**

| Historia | Resultado | Notas |
|---|---|---|
| HU-1 Página de estado | ✅ con 2 ajustes | Orden del YAML verificado contra la API real (28 activos, `ulatina` pausado no aparece) |
| HU-2 Caídas sin falsas alarmas | ✅ | 2.5 en CI |
| HU-3 Avisos por Telegram | ✅ / ⚠️ | Telegram no se probó (prohibido en la revisión); `/stop` verificado en código |
| HU-4 Post-mortems con IA | ✅ | Filtro `approved` verificado en `db.list_incidents` |
| HU-5 MCP | ✅ | Con un cliente MCP real: 4 herramientas, `resumen_estado` coincide con `/api/services`, `../incidents` rechazado sin petición HTTP |
| HU-6 Monitoreo responsable | ✅ | User-Agent real: `PanaStatusBot/0.1.0 (+…/bot/; contacto)` |

## Defectos encontrados y acción

1. El texto del banner en la interfaz es "Todos los servicios operan con normalidad", no
   "Todos los servicios operativos" → **criterio corregido**.
2. "Caído desde" se ve al abrir el servicio, no en la fila → **criterio corregido**.
3. `test_banner_general` cubre la API, no el texto ni el color → **la verificación lo indica**.
4. HU-6.1 decía "al arrancar"; la prueba valida al cargar la configuración → **corregido**.
