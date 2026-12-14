# Reglas de negocio

Cada regla dice **dónde la hace cumplir el código** y **qué prueba la verifica**. Una regla
sin prueba es una intención, no una regla.

## BR-1. Revisión de un servicio

| # | Regla | Código | Prueba |
|---|---|---|---|
| 1.1 | Una revisión es **una sola petición GET** a una URL pública; no se descarga el cuerpo y el vencimiento del certificado TLS se lee de la misma conexión. | `checker.py` | — (revisión de código) |
| 1.2 | Una revisión **falla** si hay error de red, *timeout* (15 s), certificado inválido o código HTTP ≥ 400. | `checker.py` | `test_checker.py` (500, *timeout*, DNS; certificado inválido sin prueba) |
| 1.3 | Una revisión es **lenta** si responde bien pero tarda más que `slow_threshold_ms` del servicio (3 000 ms por defecto). | `state.py` | `test_state.py` |

## BR-2. Estados e incidentes

| # | Regla | Código | Prueba |
|---|---|---|---|
| 2.1 | Una **sola falla no cambia** el estado público (puede ser un fallo de red puntual). | `state.py` | `test_state.py` |
| 2.2 | **2 fallas seguidas** (`FAILURE_THRESHOLD`) → estado `down`, se **abre un incidente** y se avisa. | `state.py`, `worker.py` | `test_state.py` |
| 2.3 | Estando `down`, **1 revisión correcta** → `up`, se **cierra el incidente** con su duración y se avisa. | `state.py`, `db.py` | `test_state.py` |
| 2.4 | **2 revisiones lentas seguidas** → `degraded`; el aviso de lentitud se envía **una sola vez**. | `state.py` | `test_state.py` |
| 2.5 | Un servicio tiene **como máximo un incidente abierto** (índice único parcial). | `db/migrations/001_schema.sql` | `integration/test_db.py` |
| 2.6 | Al **pausar** un servicio (`enabled: false`) su incidente abierto se cierra y su estado vuelve a `unknown`. | `db.py::_close_paused` | `integration/test_db.py` |

## BR-3. Avisos por Telegram

| # | Regla | Código | Prueba |
|---|---|---|---|
| 3.1 | Solo reciben aviso los suscriptores **de ese servicio** que **no estén en silencio**. | `db.py::subscribers_for` | — (verificado en revisión; prueba pendiente, backlog #23) |
| 3.2 | `/silencio N` pausa los avisos de 1 a **72 horas**; `/silencio off` los reanuda. | `bot.py` | — (manual) |
| 3.3 | Si Telegram responde 429 se respeta `retry_after`; hasta **3 intentos** en total (el 429 cuenta). | `notifier.py` | `test_notifier.py` |
| 3.4 | Si un usuario bloquea el bot (403) se **borra su suscripción**; nunca la del administrador. | `notifier.py` | `test_notifier.py` |
| 3.5 | Sin token de Telegram el sistema funciona igual y los avisos quedan en el log. | `notifier.py` | `test_notifier.py` |

## BR-4. Post-mortems con IA

| # | Regla | Código | Prueba |
|---|---|---|---|
| 4.1 | Solo se genera borrador para incidentes de **15 minutos o más** (`POSTMORTEM_MIN_MINUTES`) y solo si hay `ANTHROPIC_API_KEY`. | `postmortem.py::should_draft` | `test_postmortem.py` |
| 4.2 | La IA recibe **solo datos medidos** (cronología, errores, otros servicios caídos a la vez) y se le pide no inventar causas. | `postmortem.py` | — (revisión del *prompt*) |
| 4.3 | Nada se publica sin que el **administrador lo apruebe** por Telegram (*human in the loop*). | `bot.py::on_postmortem_review` | — (manual; la prueba solo cubre el formato de los botones) |

## BR-5. Monitoreo responsable ([ADR-0009](../adr/0009-monitoreo-responsable.md))

| # | Regla | Código | Prueba |
|---|---|---|---|
| 5.1 | El intervalo de cada servicio está entre **60 y 300 s**; otro valor impide arrancar. | `config.py` | `test_checker.py` |
| 5.2 | Solo páginas públicas; en portales con login se revisa la página de login, **nunca se envían credenciales**. | `config/services.yaml` (revisión humana en PR) | — |
| 5.3 | *User-Agent* identificable con URL y contacto; el worker **no arranca** sin `MONITOR_CONTACT`. | `config.py`, `worker.py` | — (pendiente, ver backlog) |
| 5.4 | Un sitio que da **falsos "caído"** por un problema del lado del cliente se pausa y se documenta el motivo. | `config/services.yaml` | — |

## BR-6. Privacidad y seguridad

| # | Regla | Código | Prueba |
|---|---|---|---|
| 6.1 | Del usuario de Telegram solo se guarda `chat_id`, servicios seguidos y silencio; `/stop` lo borra todo. | `db/migrations/001_schema.sql`, `bot.py` | — (manual) |
| 6.2 | La API pública es **solo lectura** y limita a **60 peticiones/min por IP**. | `api.py` | `test_api.py` (`hours` fuera de rango y 404); límite: manual |
| 6.3 | El servidor **MCP** es solo lectura, consulta la API (no la base) y valida los ids antes de armar URLs. | `mcp_server.py` | `test_mcp_server.py` |
| 6.4 | El rol de Power BI **no puede leer** suscriptores. | `db/migrations/002_reporting.sql` | `integration/test_db.py` |
| 6.5 | Secretos solo en `.env` y GitHub Secrets; **gitleaks** revisa todo el historial en CI. | `.github/workflows/ci.yml` | CI |
