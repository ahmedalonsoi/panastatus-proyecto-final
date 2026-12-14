---
name: registrar-ai-log
description: Registra una entrada en el AI Development Log de PanaStatus (docs/specs/ai-log.md). Úsala cuando la IA haya influido de forma significativa, se haya equivocado o se haya rechazado una propuesta suya.
---

# Registrar una entrada en el AI log

Registra solo lo que **cambió el rumbo**: una propuesta aceptada o rechazada, un error de
la IA detectado, o una decisión que tomó el humano. No cada *prompt*.

1. Agrega una fila al final de la tabla **Registro** de `docs/specs/ai-log.md`:
   `| # | Fecha (dd-mmm) | Fase | Agente / herramienta | Qué se solicitó | Resultado de la IA | Decisión humana / validación |`
   - Fase: una del ciclo (idea, requerimientos, UX/UI, arquitectura, desarrollo, code
     review, testing, deployment, feedback, mejoras).
   - Resultado: lo que la IA hizo **de verdad**, incluido si se equivocó.
   - Decisión: aceptado / modificado / rechazado, **quién** decidió y **cómo** se
     detectó el error (prueba, CI, revisor, revisión humana). Cita el commit si existe.
2. Si fue un error, agrégalo también a "Ejemplos de respuestas incorrectas" cuando
   aporte una lección nueva. Si se rechazó, a "Cambios propuestos por la IA y rechazados".
3. Actualiza los contadores del **Resumen**.
4. Nunca escribas una entrada que no haya ocurrido.
