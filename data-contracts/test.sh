#!/usr/bin/env bash
# Corre el contrato de datos de retail contra el Postgres de muestra.
# Requiere: uv tool install 'datacontract-cli[postgres]' --with psycopg2-binary --with packaging
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
export DATACONTRACT_POSTGRES_USERNAME="${DATACONTRACT_POSTGRES_USERNAME:-retail}"
export DATACONTRACT_POSTGRES_PASSWORD="${DATACONTRACT_POSTGRES_PASSWORD:-retail}"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# NOTA: este test falla a proposito (datos sucios plantados). Ver README.
datacontract test "$DIR/retail.datacontract.yaml"
