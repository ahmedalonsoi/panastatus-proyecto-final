---
name: agregar-servicio
description: Agrega un servicio web a monitorear en PanaStatus cumpliendo las reglas de monitoreo responsable. Úsala cuando pidan monitorear un sitio nuevo o pausar uno.
---

# Agregar (o pausar) un servicio monitoreado

Reglas que no se negocian ([ADR-0009](../../../docs/adr/0009-monitoreo-responsable.md)):
solo URLs **públicas**, en portales con login se usa la **página de login** (nunca
credenciales), intervalo entre **60 y 300 s** (portales universitarios: 300).

## Pasos

1. **Comprueba la URL** desde la terminal, una sola vez:
   `curl -sS -o /dev/null -w "%{http_code} %{time_total}s\n" -A "PanaStatusBot" <url>`
   - Debe responder 2xx/3xx sin iniciar sesión.
   - Si da error de certificado, revisa si falta el intermedio:
     `openssl s_client -connect <host>:443 -servername <host> </dev/null | grep -i verify`
     Si los navegadores lo abren pero httpx no, **no desactives la verificación TLS**:
     agrégalo con `enabled: false` y un comentario con fecha y motivo.
2. **Edita `config/services.yaml`** en la categoría correcta, respetando el orden en que
   debe aparecer en la página:
   ```yaml
   - id: nombre-corto          # a-z, 0-9 y guiones; 2 a 40 caracteres; único
     name: "Nombre visible"
     category: educacion       # una de las claves de `categories`
     url: "https://..."
     interval_seconds: 300     # 60–300
   ```
3. **Valida**: `uv run pytest tests/test_config.py -q`.
4. **Aplica**: `docker compose restart worker api` y comprueba en
   `http://localhost:8080/api/services/<id>` que aparece y tiene revisiones.
5. **Commit** en una rama `feat/servicio-<id>` con el motivo del servicio.

## Pausar un servicio

Pon `enabled: false` y un comentario `# Pausado AAAA-MM-DD: <motivo>`. No lo borres: se
conserva su historial y, al reiniciar, su incidente abierto se cierra solo.
