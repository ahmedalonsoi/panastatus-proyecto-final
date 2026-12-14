# Outcome: qué resultado busca PanaStatus

## Problema

Cuando la banca en línea, un portal del gobierno o la plataforma de la universidad no
carga, la persona no sabe si el problema es **su internet o el servicio**. En Panamá no
existe un lugar local, neutral y público que lo confirme, ni un historial que muestre
qué tan confiable es cada servicio.

## Para quién

| Usuario | Qué necesita |
|---|---|
| Ciudadano / estudiante | Saber en segundos si un servicio está caído y enterarse cuando vuelve |
| Equipo de soporte de una empresa | Enterarse de una caída de un proveedor antes de que lleguen las llamadas |
| Administrador de PanaStatus | Operar el sistema, revisar post-mortems y aprobar o pausar servicios |
| Asistente de IA (vía MCP) | Consultar el estado real en vez de responder de memoria |

## Resultado esperado

1. Una **página pública** que en 5 segundos dice si todo funciona y, si no, qué falla.
2. **Avisos por Telegram** de caída, recuperación y lentitud, solo de los servicios que
   cada persona sigue.
3. **Historial de 90 días** por servicio y de incidentes con duración y causa.
4. Un **sistema confiable y observable** que se vigila a sí mismo.
5. Los datos disponibles **para otras herramientas**: API REST, Power BI y MCP.

## Métricas de éxito

| Métrica | Meta | Cómo se mide |
|---|---|---|
| Servicios monitoreados | 15 a 25 | `config/services.yaml` (hoy: 29 definidos, 28 activos) |
| Tiempo desde la caída hasta el aviso | < 3 min | 2 revisiones × intervalo (60–90 s en bancos y gobierno) |
| Falsas alarmas | < 5 % de los avisos | Incidentes cerrados en ≤ 1 revisión / total |
| Disponibilidad del propio monitor | ≥ 99,5 % | SLO en [docs/slo.md](../slo.md), panel de Grafana |
| Calidad del código | CI en verde en cada PR | Ruff, mypy, pytest (cobertura ≥ 45 %), Vitest, gitleaks, Trivy |

## Fuera de alcance

- Monitorear desde varias regiones (hoy es un solo punto de vista).
- Iniciar sesión en los portales o medir funciones internas: solo páginas públicas.
- Garantizar que el resultado coincide con lo que vive cada usuario: la página lo aclara.
