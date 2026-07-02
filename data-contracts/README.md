# Data Contracts

Pilar 2 del lab: **contratos de datos** con [datacontract-cli](https://cli.datacontract.com/)
sobre el dominio `retail` del Postgres de muestra.

## Archivos

| Archivo | Que es |
|---|---|
| `retail.datacontract.yaml` | El contrato (Data Contract Specification 1.1.0): esquema esperado + reglas de calidad. Fuente de verdad. |
| `retail.odcs.yaml` | Exportado al estandar **ODCS** (Open Data Contract Standard, apiVersion v3.1.0). |
| `retail.contract.html` | Documentacion navegable del contrato (abrir en el navegador). |
| `test.sh` | Corre el contrato contra el Postgres. |

## Instalacion (una vez)

datacontract-cli necesita el backend de Postgres, que a su vez usa `ibis`
(que requiere `psycopg2` y `packaging`, no incluidos por defecto):

```bash
uv tool install 'datacontract-cli[postgres]' --with psycopg2-binary --with packaging
```

## Probar el contrato

```bash
./data-contracts/test.sh
```

o manualmente:

```bash
export DATACONTRACT_POSTGRES_USERNAME=retail
export DATACONTRACT_POSTGRES_PASSWORD=retail
datacontract test data-contracts/retail.datacontract.yaml
```

## Importante: el test FALLA a proposito

El contrato exige `email` no nulo y `unit_price >= 0`, pero el seed tiene datos
sucios plantados. Por eso el test reporta:

- `customers.email` tiene valores faltantes (2 nulos)
- `No debe haber emails nulos` -> custom_sql = 2 (esperado 0)
- `El precio unitario no puede ser negativo` -> hay 1 producto con precio < 0

Esto es exactamente el valor de un data contract: **detecta datos que violan
lo acordado** antes de que lleguen a consumo. Si limpias los datos (o ajustas
las reglas), el test pasa a verde.

## Exportar a otros formatos

```bash
datacontract export odcs     data-contracts/retail.datacontract.yaml --output data-contracts/retail.odcs.yaml
datacontract export html     data-contracts/retail.datacontract.yaml --output data-contracts/retail.contract.html
datacontract export dbt-models data-contracts/retail.datacontract.yaml   # y muchos mas: sql, avro, jsonschema, ...
```
