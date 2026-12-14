# AI Development Log

Registro de cómo se usó la IA en el desarrollo: qué se le pidió, qué devolvió y **qué
decidió el humano**. No se registra cada *prompt*, solo lo que cambió el rumbo del
proyecto, los errores de la IA y las decisiones que no se le delegaron.

- **Herramientas:** Claude Code (modelos Claude Opus) como agente principal y subagentes;
  API de Claude dentro del producto (post-mortems); servidor MCP propio.
- **Director del proyecto (humano):** Ahmed Alonso.
- **Periodo:** 23-nov-2026 a 14-dic-2026.

## Resumen

| Indicador | Valor |
|---|---|
| Entradas registradas | 24 |
| Respuestas o código **incorrectos** de la IA detectados y corregidos | 14 |
| Propuestas de la IA **rechazadas o modificadas** por el humano o el revisor | 3 |
| Decisiones tomadas **por el humano** | 8 |
| Cómo se detectaron los errores | Pruebas automatizadas, CI, linters, prueba contra el sistema real, agente Revisor y revisión humana |

## Registro

| # | Fecha | Fase | Agente / herramienta | Qué se solicitó | Resultado de la IA | Decisión humana / validación |
|---|---|---|---|---|---|---|
| 1 | 23-nov | Idea y arquitectura | Claude (chat) | Proponer un proyecto para el puesto de Analista de Soluciones y su arquitectura | Propuesta PanaStatus: 6 funcionalidades, 9 componentes, plan de 8 semanas | **Aceptada.** El director eligió el tema, las categorías y el alcance mínimo |
| 2 | 23-nov | Desarrollo | Claude Code (Desarrollador) | Fases 1 y 2: checker, máquina de estados, base, bot, API, página | Código + pruebas de la máquina de estados | Aceptado tras pasar las pruebas; regla de 2 fallas validada con `test_state.py` |
| 3 | 23-nov | Infraestructura | Claude Code | Servidor en Oracle Cloud con OpenTofu | Usó límites del plan gratuito **desactualizados** (4 OCPU / 24 GB) | **Error de la IA.** Se verificó la documentación vigente y se corrigió a 2 OCPU / 12 GB (`c69fc1a`) |
| 4 | 23-nov | Observabilidad | Claude Code | Dashboard de Grafana | El panel "Fallas (1 h)" mostraba *No data* cuando no había fallas | **Error de la IA** detectado al revisar el dashboard; corregido para mostrar 0 % (`8e0a405`) |
| 5 | 23-nov | Repositorio | Claude Code | Publicar el repositorio | Los commits llevaban el correo personal del director | **Decisión humana:** usar el correo *noreply* de GitHub; se reescribió el historial y la copia vieja nunca se publica |
| 6 | 24-nov | Despliegue | Claude Code | Desplegar en Oracle Cloud | Recomendó Oracle Always Free como mejor opción | **Decisión humana:** sin acceso a la cuenta, el proyecto queda **local** con Docker Compose; el código de nube se conserva |
| 7 | 24-nov | CI/CD | Claude Code | Diagnosticar el fallo de Trivy en CI | Diagnóstico: falso positivo (texto de ejemplo del SDK de Anthropic parecía una clave de GCP) | **Aceptado:** Trivy escanea solo vulnerabilidades y gitleaks cubre secretos; imagen sin caché (505 → 396 MB) |
| 8 | 24-nov | Repositorio | Claude Code | Hacer *push* a GitHub | Intentó autenticarse desde una terminal no interactiva y falló | **Humano:** el director hizo el *push* desde su terminal; desde entonces cada *push* requiere su OK |
| 9 | 24-nov | Requerimientos | Claude Code | Categoría Educación con portales UTP y otras universidades | Investigó y agregó eCampus, Virtual, Matrícula y 7 universidades | **Pedido y validado por el director** |
| 10 | 24-nov | Testing | Claude Code | Investigar por qué la Universidad Latina salía "caída" | Causa: el sitio no envía el certificado intermedio (los navegadores lo completan, httpx no) | **Decisión humana:** no debilitar la verificación TLS (inseguro); pausar el servicio documentando el motivo (ADR-0009) |
| 11 | 24-nov | Desarrollo | Claude Code | API de servicios | Ordenaba alfabéticamente, ignorando el orden del YAML; al pausar, el incidente quedaba "en curso" para siempre | **Errores de la IA** detectados al revisar la página; corregidos con pruebas (`3a91b02`) |
| 12 | 24-nov | UX/UI | Claude Code | Rediseño de la página | Usó `Date.now()` durante el render (componente impuro) | **Error** detectado por ESLint; corregido |
| 13 | 25-nov | Calidad | Claude Code | Activar mypy | Su propio código tenía **51 errores de tipos** | Corregidos todos (plugin de Pydantic, *helpers* tipados en el bot) |
| 14 | 25-nov | Testing | Claude Code | Pruebas del frontend con Vitest | Eligió Vitest 3.2.4, con vulnerabilidades conocidas; luego un *lockfile* generado en Windows rompía la CI en Linux | **Errores** detectados por `npm audit` y CI; Vitest 5.1.0, Node 24 y *lockfile* generado en Linux |
| 15 | 25-nov | Repositorio | Claude Code | Commit de calidad | Subió por error el archivo `.coverage` | **Error** detectado en la revisión del commit; eliminado e ignorado |
| 16 | 25-nov | Documentación | Claude Code | Documentación de nivel senior | Escribió nombres de métricas y condiciones de alertas que no coincidían con el código, y exageró la CSP y el "sin root" | **Errores** detectados al contrastar la documentación con el código; corregidos antes de publicar |
| 17 | 25-nov | Documentación | Claude Code | Guía de estudio en PDF | Contó 78 pruebas; eran 72 | **Error** detectado al recontar; corregido |
| 18 | 14-dic | Requerimientos | Claude Code | Adaptar el proyecto a la guía del Proyecto Final | Plan: MCP, specs, agentes con roles, skills, AI log, PRs | **Decisión humana:** tema PanaStatus, repositorio nuevo, prioridad a la presentación del 14-dic |
| 19 | 14-dic | Desarrollo | Claude Code (Desarrollador) | Servidor MCP con el estado de los servicios | 4 herramientas; usó el estado `slow`, pero el sistema usa `degraded` | **Error** detectado por la prueba de punta a punta contra la API real; corregido y cubierto por prueba |
| 20 | 14-dic | Code review | Subagente **Revisor** | Revisar `feat/mcp-server` | 8 hallazgos; el más importante: un id como `../incidents` alcanzaba otras rutas de la API (verificado contra la API real) | 7 aceptados, **1 rechazado** (paralelizar 2 GET: no aporta). Reporte en `docs/revisiones/` |
| 21 | 14-dic | Specs | Claude Code (Documentador) | Reglas de negocio con su prueba | Atribuyó reglas a pruebas que **no existían** (p. ej., `MONITOR_CONTACT`, silencio) | **Error** detectado al contrastar con los nombres reales de las pruebas; marcadas como pendientes en el backlog (#23) |
| 22 | 14-dic | Specs | Claude Code (Documentador) | Modelo de datos | Afirmó que `checks` usa compresión de TimescaleDB; no está activada | **Error** detectado al revisar las migraciones; corregido y agregado al backlog (#24) |
| 23 | 14-dic | Arquitectura | Subagente **Arquitecto** | Verificar que las specs dicen la verdad respecto al código | 15 discrepancias. La más grave: la meta "aviso en < 3 min" **no se cumple** con el intervalo real de 180 s (son ~3–6 min); además, un archivo mal citado y lecturas de `checks` mal descritas | **Errores del Documentador** corregidos; la meta incumplida se declara en `outcome.md` y pasa al backlog (#25). Reporte en `docs/revisiones/` |
| 24 | 14-dic | Testing | Subagente **QA** | Verificar los 26 criterios de aceptación contra pruebas y sistema real | 73 pruebas en verde; las 22 pruebas citadas existen. 2 criterios no coincidían con la interfaz (texto del banner, dónde se ve "Caído desde") | **Errores de la spec** corregidos; criterios de integración y Telegram quedan para CI y demo. Reporte en `docs/revisiones/` |

## Ejemplos de respuestas incorrectas de la IA

1. **Datos desactualizados** (#3): límites del plan gratuito de Oracle de años anteriores.
   Lección: verificar en la fuente oficial cualquier dato que cambie con el tiempo.
2. **Suposición sin verificar** (#19): el agente inventó el nombre de un estado (`slow`)
   en vez de leerlo del código. Lo atrapó una prueba contra el sistema real, no las
   pruebas unitarias, porque estas usaban la misma suposición.
3. **Documentación que suena bien pero no es cierta** (#16, #21, #22): la IA describió
   pruebas, métricas y funciones que no existían. Lección: toda afirmación de la
   documentación se contrasta con el código.
4. **Seguridad** (#20): el Desarrollador no validó un parámetro que se inserta en una URL;
   lo encontró el Revisor, un agente distinto con contexto limpio.
5. **Una meta que el sistema no cumplía** (#23): la spec prometía avisos en < 3 min sin
   comprobar los intervalos reales. Lo detectó el agente Arquitecto contrastando la spec
   con `config/services.yaml`.

## Cambios propuestos por la IA y rechazados

| Propuesta | Quién la rechazó | Por qué |
|---|---|---|
| Desplegar en Oracle Cloud como mejor opción calidad-precio (#6) | Director | Sin acceso a la cuenta; se priorizó el sistema local completo |
| Paralelizar los 2 GET de `resumen_estado` (sugerencia del Revisor, #20) | Agente Desarrollador, con visto bueno del director en el PR | Complejidad sin beneficio real en uso local |
| Hacer una petición extra para comprobar que el servicio existe en `incidentes_recientes` (Revisor, #20) | Agente Desarrollador (aceptado solo en parte) | Se valida el formato y se documenta; una petición extra por llamada no compensa |

Por diseño, el sistema tampoco deja que la IA actúe sola donde importa: los
post-mortems generados por IA nunca se publican sin aprobación humana
([ADR-0007](../adr/0007-ia-con-revision-humana.md)).

## Decisiones tomadas por el humano

1. El tema, el problema y el público objetivo del proyecto.
2. Qué servicios y categorías monitorear (incluida Educación).
3. Privacidad: correo *noreply* en los commits; mínimo de datos de usuarios.
4. Sin nube por ahora; el sistema corre local.
5. Pausar un servicio con falsos positivos en vez de debilitar la seguridad.
6. Ningún *push*, publicación o gasto sin su autorización explícita.
7. Aprobar y unir cada PR.
8. Repositorio separado para el curso y prioridad a la presentación.

## Lecciones

- **La IA acelera la escritura; las pruebas protegen la calidad.** 12 errores de la IA
  llegaron a detectarse antes de `main` gracias a pruebas, linters, CI y revisión.
- **Un segundo agente con contexto limpio encuentra lo que el autor no ve** (#20).
- **Probar contra el sistema real** atrapa suposiciones que las pruebas unitarias
  comparten con el código (#19).
- **El humano decide lo irreversible:** publicar, gastar, datos personales y seguridad.
