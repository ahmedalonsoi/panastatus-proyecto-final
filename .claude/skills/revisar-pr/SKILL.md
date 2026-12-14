---
name: revisar-pr
description: Lista de verificación para revisar una rama o PR de PanaStatus. La usa el agente revisor antes de que el director apruebe.
---

# Revisar un PR de PanaStatus

Obtén el diff con `git diff main...<rama>` y la lista de archivos con `--stat`.

## 1. Correctitud
- [ ] Los nombres de estados, campos y configuraciones coinciden con el código real
      (`state.py`: up/degraded/down/unknown; modelos de `api.py`; `config.py`).
- [ ] Las reglas de `docs/specs/business-rules.md` se siguen cumpliendo.
- [ ] Casos límite: listas vacías, `None`, valores fuera de rango, servicio pausado.

## 2. Seguridad
- [ ] Ninguna entrada externa llega sin validar a una URL, SQL o comando
      (SQL siempre parametrizado con `$1`, ids validados con el patrón de `config.py`).
- [ ] No se exponen datos de `subscribers` ni secretos; nada nuevo en `.env.example` sin
      comentario.
- [ ] No se debilitan TLS, límites de peticiones ni cabeceras de seguridad.

## 3. Pruebas
- [ ] Cada criterio de aceptación tocado tiene prueba o está marcado como demo/manual.
- [ ] `uv run pytest -m "not integration" -q` pasa; si cambió SQL, también la integración.

## 4. Documentación
- [ ] Specs, ADR y CHANGELOG reflejan el cambio y **dicen la verdad** (verifica con grep).

## Reporte
Veredicto (APROBAR / APROBAR CON CAMBIOS / RECHAZAR) y hallazgos numerados con
severidad, archivo:línea, escenario que falla y sugerencia. Guárdalo en
`docs/revisiones/AAAA-MM-DD-<rama>.md` con la acción tomada para cada hallazgo.
