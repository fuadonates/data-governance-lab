#!/usr/bin/env bash
# Corre las 3 fases de ingesta de la fuente Postgres "retail" hacia OpenMetadata:
#   1. metadata   -> cataloga esquemas/tablas/columnas/vistas (+ linaje de vistas)
#   2. profiler   -> metricas de calidad por columna (nulos, distintos, min/max)
#   3. classify   -> datos de muestra + deteccion/etiquetado de PII
#
# Requisitos: el stack levantado (docker compose up -d) y OpenMetadata healthy.
# Uso: ./openmetadata/ingestion/run-ingestion.sh
set -euo pipefail

OM_URL="${OM_URL:-http://localhost:8585}"
OM_ADMIN_EMAIL="${OM_ADMIN_EMAIL:-admin@open-metadata.org}"
OM_ADMIN_PASS="${OM_ADMIN_PASS:-admin}"
CONTAINER="${OM_INGESTION_CONTAINER:-openmetadata_ingestion}"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ">> Obteniendo token de admin desde $OM_URL ..."
PW_B64=$(printf '%s' "$OM_ADMIN_PASS" | base64)
TOKEN=$(curl -s -X POST "$OM_URL/api/v1/users/login" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$OM_ADMIN_EMAIL\",\"password\":\"$PW_B64\"}" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['accessToken'])")
[ -n "$TOKEN" ] || { echo "ERROR: no se pudo obtener el token"; exit 1; }

run_wf() {
  local cmd="$1" file="$2"
  local tmp; tmp=$(mktemp)
  sed "s|__OM_JWT__|$TOKEN|" "$DIR/$file" > "$tmp"
  chmod 644 "$tmp"   # el comando corre como 'airflow' dentro del contenedor
  docker cp "$tmp" "$CONTAINER:/tmp/$file" >/dev/null
  rm -f "$tmp"
  echo ">> Corriendo '$cmd' ($file) ..."
  docker exec "$CONTAINER" metadata "$cmd" -c "/tmp/$file"
}

run_wf ingest   postgres-metadata.yaml
run_wf profile  postgres-profiler.yaml
run_wf classify postgres-classify.yaml

echo ">> Listo. Revisa el catalogo en $OM_URL"
