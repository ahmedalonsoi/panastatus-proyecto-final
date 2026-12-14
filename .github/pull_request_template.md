## Autoría

- **Autor:** <!-- humano / agente (rol: desarrollador, documentador, ...) -->
- **Revisión del agente Revisor:** <!-- enlace a docs/revisiones/... o "no aplica" -->
- **Issue:** <!-- #n -->

## Qué cambia y por qué

<!-- El problema que resuelve y la decisión tomada. Enlaza el issue si existe. -->

## Cómo se probó

<!-- Pruebas nuevas, comandos ejecutados, capturas si cambia la interfaz. -->

## Checklist

- [ ] Pruebas, lint y tipos en verde (`pre-commit run --all-files`)
- [ ] Si cambia el esquema: migración **nueva** en `db/migrations/` (ninguna editada)
- [ ] Si cambia la interfaz: revisada en móvil y en modo oscuro
- [ ] Si es una decisión de arquitectura: ADR en `docs/adr/`
- [ ] Documentación y `CHANGELOG.md` actualizados
- [ ] Sin secretos ni datos personales en el diff
- [ ] Si la IA influyó de forma significativa o se equivocó: entrada en `docs/specs/ai-log.md`
- [ ] **Aprobado por el director del proyecto (humano)** antes de unir
