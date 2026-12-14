# Modelo de datos

PostgreSQL 17 con la extensión **TimescaleDB**. Esquema versionado en `db/migrations/`
(`001_schema.sql`, `002_reporting.sql`), aplicado por el servicio `migrate` y probado dos
veces seguidas en CI para garantizar que es idempotente.

## Diagrama entidad-relación

```mermaid
erDiagram
    services ||--o{ checks : "tiene"
    services ||--o{ incidents : "tiene"
    incidents ||--o| postmortems : "puede tener"
    subscribers }o--o{ services : "sigue (arreglo de ids)"

    services {
        text id PK "patrón a-z 0-9 - (validado en config.py)"
        text name
        text category "bancos | gobierno | educacion | globales"
        text url
        int interval_seconds "60 a 300 (validado en config.py)"
        int slow_threshold_ms
        bool enabled
        text status "unknown | up | degraded | down"
        int consecutive_failures
        int consecutive_slow
        timestamptz failing_since
    }
    checks {
        timestamptz time "hypertable, chunks de 7 días"
        text service_id FK
        bool ok
        int status_code
        int latency_ms
        text error
        int ssl_days_left
    }
    incidents {
        bigint id PK
        text service_id FK "máx. 1 abierto por servicio"
        timestamptz started_at
        timestamptz resolved_at "NULL = en curso"
        text cause
        interval duration "columna calculada"
    }
    postmortems {
        bigint id PK
        bigint incident_id FK "único"
        text draft "texto generado por IA"
        text status "draft | approved | rejected"
    }
    subscribers {
        bigint chat_id PK
        text_array services "índice GIN"
        timestamptz muted_until
    }
```

## Tablas y objetos

| Objeto | Qué guarda | Detalle |
|---|---|---|
| `services` | Catálogo y **estado actual** de cada servicio | Se sincroniza desde `config/services.yaml` al arrancar; lo que sale del YAML se desactiva, no se borra |
| `checks` | **Cada revisión** (serie de tiempo) | Hypertable; **retención de 180 días**; es la única tabla que crece rápido |
| `checks_daily` | Resumen por servicio y día de Panamá | Agregado continuo de TimescaleDB; alimenta la barra de 90 días |
| `incidents` | Cada caída confirmada | Índice único parcial: un solo incidente abierto por servicio |
| `postmortems` | Borrador de IA y su revisión | Solo los `approved` se muestran al público |
| `subscribers` | Suscripciones del bot | Solo `chat_id`, servicios y silencio: **nada de nombres ni teléfonos** |
| esquema `reporting` | Vistas en estrella para Power BI | El rol `powerbi_reader` no puede leer `subscribers` |
| `schema_migrations` | Migraciones aplicadas | La usa `db/migrate.sh` |

## Volumen estimado

Con la configuración actual (18 servicios cada 180 s y 10 cada 300 s) son **≈ 11 500 filas por día** en `checks` (máximo teórico con todo a 60 s: ≈ 40 000).
Con retención de 180 días (TimescaleDB descarta *chunks* enteros de 7 días, sin `DELETE`
fila por fila), cabe holgadamente en un servidor pequeño. Activar la compresión nativa
de TimescaleDB queda en el backlog. La barra de 90 días y `reporting.fact_service_daily` leen
`checks_daily`; la latencia, la disponibilidad de 24 h y `fact_latency_hourly` leen `checks`
acotado en el tiempo.
