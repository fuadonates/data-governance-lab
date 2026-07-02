# data-governance-lab

Laboratorio local de **data governance** con herramientas open source, como
alternativa gratuita a Collibra. Cubre los cuatro pilares:

| Pilar | Herramienta elegida | Estado |
|---|---|---|
| Catalogo + Governance + Linaje | **OpenMetadata** 1.13.1 + Domains | Listo |
| Data quality | OpenMetadata (perfilado) + contratos | Listo (base) / Soda pendiente |
| Data contracts | **datacontract-cli** (Data Contract Spec + ODCS) | Listo (`data-contracts/`) |
| Linaje de pipelines (opcional) | OpenLineage + Marquez | Pendiente |

**7 dominios** (esquemas) catalogados: `retail`, `hr`, `finance`, `marketing`,
`inventory`, `staging`, `analytics` — ~46k filas, con enums, materialized views,
funciones/procedimientos y una tabla particionada. Registrados como **Domains**
en OpenMetadata (ver `openmetadata/governance/setup-domains.py`).

## Arquitectura

![Arquitectura del laboratorio](openmetadata/docs/architecture.png)

## Documentacion

Documentos generados en [`openmetadata/docs/`](openmetadata/docs/) (reproducibles
con los scripts en `openmetadata/docs/_gen/`):

| Documento | Formato | Enlace |
|---|---|---|
| Resumen ejecutivo | PDF | [executive-summary.pdf](openmetadata/docs/executive-summary.pdf) |
| Documentacion tecnica | PDF | [technical-documentation.pdf](openmetadata/docs/technical-documentation.pdf) |
| Presentacion (ejecutivo + tecnico + arquitectura) | PPTX | [data-governance-lab.pptx](openmetadata/docs/data-governance-lab.pptx) |
| Diagrama de arquitectura | PNG | [architecture.png](openmetadata/docs/architecture.png) |

## Que hay montado

- **OpenMetadata** via su Compose oficial (sin modificar), en `openmetadata/`.
- **Fuente de datos nueva**: un Postgres `retail` con datos de muestra que
  incluye PII (email, telefono) y **problemas de calidad intencionales**
  (emails nulos/duplicados, precio negativo, `status` sin normalizar, montos
  nulos) para tener algo real que catalogar, clasificar y auditar.

## Requisitos

- Docker con **>= 6 GiB de RAM y 4 vCPU** disponibles (lo pide OpenMetadata).
- Puertos libres en el host: `8585` (UI OM), `8586`, `5434` (Postgres muestra).

## Levantar el stack

```bash
cd ~/Documents/data-governance-lab
docker compose up -d
```

La primera vez descarga varias imagenes (unos GB) y OpenMetadata tarda unos
minutos en migrar la base y quedar `healthy`. Seguir el arranque:

```bash
docker compose logs -f openmetadata-server   # esperar "Started @..."
```

- **UI OpenMetadata:** http://localhost:8585
- **Login por defecto:** `admin@open-metadata.org` / `admin`

## Conectar la fuente de datos en OpenMetadata

### Opcion A (rapida): script de ingesta

Deja el catalogo poblado (metadata + perfilado + PII) sin tocar la UI:

```bash
./openmetadata/ingestion/run-ingestion.sh
```

Corre 3 fases contra la fuente `retail_sample`: `metadata` (catalogo),
`profile` (calidad por columna) y `classify` (datos de muestra + deteccion de
PII). Los YAML viven en `openmetadata/ingestion/`.

### Opcion B (manual, para aprender la UI)

En la UI: **Settings -> Services -> Databases -> Add New Service -> Postgres**,
y usar estos datos (la ingesta corre dentro de la red Docker, por eso el host
es el nombre del servicio, no `localhost`):

| Campo | Valor |
|---|---|
| Host and Port | `sample-postgres:5432` |
| Username | `retail` |
| Password | `retail` |
| Database | `retaildb` |

Luego agregar y correr los pipelines de **Metadata**, **Profiler** (calidad) y
**Lineage**. El linaje deberia dibujar `analytics.customer_ltv` a partir de
`retail.customers`, `retail.orders` y `retail.payments`.

### Acceso directo al Postgres (desde WSL)

```bash
# puerto 5434 en el host -> 5432 en el contenedor
psql "postgresql://retail:retail@localhost:5434/retaildb"
```

## Datos de muestra

Esquemas:

- `retail`  -> `customers`, `products`, `orders`, `order_items`, `payments`
- `analytics` -> vistas `customer_ltv`, `orders_without_payment` (derivadas, para linaje)

Los scripts de inicializacion viven en `sample-source/init/` y se ejecutan en
orden al crear el contenedor por primera vez.

## Parar / limpiar

```bash
docker compose down       # detiene, conserva datos
docker compose down -v    # detiene y BORRA volumenes (empezar de cero)
```

## Roadmap

1. [x] OpenMetadata + fuente de datos nueva.
2. [x] Dataset ampliado a 7 dominios + Domains en OpenMetadata.
3. [x] Data contracts con `datacontract-cli` (Data Contract Spec + ODCS) sobre `retail`.
4. [ ] Checks de calidad con Soda Core en `sample-source/quality/`.
5. [ ] Extender contratos a mas dominios (hr, finance) y publicarlos en OpenMetadata.
6. [ ] (Opcional) Linaje de pipelines con OpenLineage/Marquez.
