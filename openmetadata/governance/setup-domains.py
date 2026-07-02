#!/usr/bin/env python3
"""Crea Domains en OpenMetadata (uno por esquema del Postgres de muestra) y
asigna cada tabla/vista/materialized view a su dominio.

Solo usa la libreria estandar (urllib). Requiere el stack levantado.
Uso: python3 openmetadata/governance/setup-domains.py
"""
import base64
import json
import os
import urllib.request

OM = os.environ.get("OM_URL", "http://localhost:8585")
EMAIL = os.environ.get("OM_ADMIN_EMAIL", "admin@open-metadata.org")
PASSWORD = os.environ.get("OM_ADMIN_PASS", "admin")
SERVICE_DB = "retail_sample.retaildb"

# esquema -> (displayName, descripcion, domainType)
DOMAINS = {
    "retail":    ("Retail", "Ventas, clientes y productos", "Source-aligned"),
    "hr":        ("HR", "Personas, remuneraciones y organizacion", "Source-aligned"),
    "finance":   ("Finance", "Facturacion, cuentas y transacciones", "Source-aligned"),
    "marketing": ("Marketing", "Campanas, leads y eventos de email", "Source-aligned"),
    "inventory": ("Inventory", "Proveedores, bodegas y stock", "Source-aligned"),
    "staging":   ("Staging", "Datos crudos recien ingestados", "Source-aligned"),
    "analytics": ("Analytics", "Marts y vistas de consumo cross-dominio", "Consumer-aligned"),
}


def req(method, path, token, body=None, ctype="application/json"):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(OM + path, data=data, method=method)
    r.add_header("Content-Type", ctype)
    if token:
        r.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(r) as resp:
        raw = resp.read().decode()
        return json.loads(raw) if raw else {}


def login():
    pw = base64.b64encode(PASSWORD.encode()).decode()
    out = req("POST", "/api/v1/users/login", None, {"email": EMAIL, "password": pw})
    return out["accessToken"]


def main():
    token = login()

    # 1) upsert dominios y recolectar sus ids
    dom_id = {}
    for schema, (disp, desc, dtype) in DOMAINS.items():
        d = req("PUT", "/api/v1/domains", token,
                {"name": disp, "displayName": disp, "description": desc, "domainType": dtype})
        dom_id[schema] = d["id"]
        print(f"  domain {disp:<10} -> {d['id']}")

    # 2) listar tablas del servicio y asignarlas a su dominio
    tables = req("GET", f"/api/v1/tables?database={SERVICE_DB}&limit=1000&fields=domains", token)["data"]
    assigned = 0
    for t in tables:
        schema = t["fullyQualifiedName"].split(".")[2]
        if schema not in dom_id:
            continue
        patch = [{"op": "add", "path": "/domains",
                  "value": [{"id": dom_id[schema], "type": "domain"}]}]
        req("PATCH", f"/api/v1/tables/{t['id']}", token, patch,
            ctype="application/json-patch+json")
        assigned += 1
    print(f"  asignados {assigned} assets a sus dominios")


if __name__ == "__main__":
    main()
