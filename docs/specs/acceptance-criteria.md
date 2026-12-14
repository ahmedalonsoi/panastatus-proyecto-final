# Criterios de aceptación

Formato: historia de usuario (*Como… quiero… para…*) y criterios **Dado / Cuando /
Entonces**. La columna "Verificación" dice cómo se comprueba: prueba automatizada,
prueba en la demo o revisión manual. Los ids `HU-x` corresponden al [backlog](backlog.md).

## HU-1. Saber si un servicio está caído

*Como ciudadano, quiero ver en una página si un servicio está funcionando, para saber si
el problema es mi internet o el servicio.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** que todos los servicios responden, **cuando** abro la página, **entonces** veo "Todos los servicios operan con normalidad". | `test_api.py::test_banner_general` (estado general de la API) + demo (texto y color) |
| 2 | **Dado** un servicio caído, **cuando** abro la página, **entonces** el banner indica incidencia, el servicio aparece en rojo con la etiqueta "Caído" y, al abrirlo, "Caído desde". | `test_api.py::test_banner_general` (estado general de la API) + demo (texto y color) |
| 3 | **Dado** cualquier estado, **cuando** veo un servicio, **entonces** su estado se muestra con color **y** texto (no solo color). | Revisión de UI (`StatusBadge.tsx`) |
| 4 | **Dado** el archivo de configuración, **cuando** abro la página, **entonces** las categorías y servicios aparecen en el orden del YAML. | `test_api.py::test_servicios_en_orden_de_categorias_del_yaml` |

## HU-2. Confirmar caídas sin falsas alarmas

*Como suscriptor, quiero que solo me avisen de caídas reales, para no ignorar los avisos.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** un servicio `up`, **cuando** falla una sola revisión, **entonces** sigue `up` y no hay aviso. | `test_state.py::test_una_sola_falla_no_es_caida` |
| 2 | **Dado** un servicio `up`, **cuando** fallan 2 revisiones seguidas, **entonces** pasa a `down`, se abre un incidente y se avisa una vez. | `test_state.py::test_dos_fallas_seguidas_confirman_caida_desde_la_primera`, `test_caida_no_se_notifica_dos_veces` |
| 3 | **Dado** un servicio `down`, **cuando** una revisión es correcta, **entonces** pasa a `up`, el incidente se cierra con su duración y se avisa. | `test_state.py::test_recuperacion`, `test_notifier.py::test_recuperacion_incluye_duracion` |
| 4 | **Dado** un servicio, **cuando** responde lento 2 veces seguidas, **entonces** pasa a `degraded` y avisa una sola vez. | `test_state.py::test_lentitud_requiere_dos_seguidas_y_avisa_una_vez` |
| 5 | **Dado** un servicio con incidente abierto, **cuando** se intenta abrir otro, **entonces** la base lo impide. | `integration/test_db.py::test_solo_un_incidente_abierto_por_servicio` |

## HU-3. Recibir avisos en Telegram

*Como usuario de Telegram, quiero suscribirme solo a los servicios que uso, para recibir
avisos útiles.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** el bot, **cuando** uso `/servicios` y toco un servicio, **entonces** me suscribo; si lo toco de nuevo, me desuscribo. | `integration/test_db.py::test_suscripcion_se_alterna_de_forma_atomica` + demo |
| 2 | **Dado** que Telegram limita los envíos (429), **cuando** se avisa, **entonces** se espera `retry_after` y se reintenta. | `test_notifier.py::test_429_respeta_retry_after_y_reintenta` |
| 3 | **Dado** un usuario que bloqueó el bot, **cuando** se le envía un aviso, **entonces** se borra su suscripción (nunca la del admin). | `test_notifier.py::test_403_de_suscriptor_lo_borra`, `test_403_del_admin_nunca_lo_borra` |
| 4 | **Dado** un suscriptor, **cuando** usa `/stop`, **entonces** se borran todos sus datos. | Manual (demo) |

## HU-4. Post-mortems con IA revisados por un humano

*Como administrador, quiero un borrador de post-mortem generado por IA para incidentes
largos, para documentarlos rápido sin publicar nada que no haya revisado.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** un incidente de menos de 15 min, **cuando** se resuelve, **entonces** no se genera borrador. | `test_postmortem.py::test_should_draft` |
| 2 | **Dado** un incidente de 15 min o más, **cuando** se resuelve, **entonces** se genera un borrador y llega al admin con botones Aprobar / Rechazar. | `test_postmortem.py::test_draft_devuelve_solo_texto_y_usa_parametros_correctos`, `test_botones_de_revision` |
| 3 | **Dado** un borrador, **cuando** el admin no lo aprueba, **entonces** no aparece en la página pública. | Revisión de código (`db.list_incidents` filtra `approved`) |

## HU-5. Consultar PanaStatus desde un asistente de IA (MCP)

*Como persona que usa un asistente de IA, quiero preguntarle por el estado de los
servicios de Panamá, para obtener datos reales en vez de respuestas inventadas.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** el servidor MCP, **cuando** un cliente lista herramientas, **entonces** ve 4 herramientas de solo lectura con descripción. | `test_mcp_server.py::test_expone_cuatro_herramientas_de_solo_lectura` |
| 2 | **Dado** servicios caídos o lentos, **cuando** pido `resumen_estado`, **entonces** recibo el estado general y solo los servicios con problemas. | `test_mcp_server.py::test_resumen_lista_solo_los_servicios_con_problemas` |
| 3 | **Dado** un id malicioso como `../incidents`, **cuando** pido el detalle, **entonces** recibo un error y no se hace ninguna petición. | `test_mcp_server.py::test_id_invalido_no_llega_a_otras_rutas` |
| 4 | **Dado** que la API está apagada, **cuando** uso cualquier herramienta, **entonces** el error explica cómo levantarla. | `test_mcp_server.py::test_api_apagada_explica_como_levantarla` |
| 5 | **Dado** Claude Code en el repositorio, **cuando** pregunto "¿qué servicios están caídos?", **entonces** responde con datos de la API. | Demo (`.mcp.json`) |

## HU-6. Monitoreo responsable

*Como dueño de un sitio monitoreado, quiero que el monitor no genere carga y sea
identificable, para no confundirlo con un ataque.*

| # | Dado / Cuando / Entonces | Verificación |
|---|---|---|
| 1 | **Dado** un servicio con intervalo fuera de 60–300 s, **cuando** se carga la configuración, **entonces** se rechaza. | `test_checker.py::test_intervalos_fuera_de_1_a_5_minutos_se_rechazan` |
| 2 | **Dado** un servicio pausado, **cuando** arranca el sistema, **entonces** su incidente abierto se cierra y su estado queda `unknown`. | `integration/test_db.py::test_pausar_un_servicio_cierra_su_incidente` |
| 3 | **Dado** cualquier revisión, **cuando** sale la petición, **entonces** lleva un *User-Agent* con URL y contacto. | Revisión de código (`checker.py`) |

## Definición de terminado (para cualquier PR)

- [ ] CI en verde: Ruff, mypy, pytest (cobertura ≥ 45 %), integración, frontend, gitleaks.
- [ ] Criterios de aceptación de la historia cubiertos por pruebas o marcados como demo/manual.
- [ ] Specs, ADR y CHANGELOG actualizados si cambia el comportamiento.
- [ ] Revisado por el agente Revisor y **aprobado por el director (humano)**.
