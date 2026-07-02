#!/usr/bin/env python3
"""Genera el diagrama de arquitectura del lab (PNG) con matplotlib."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "architecture.png")

NAVY   = "#16233a"
NAVY2  = "#22314f"
TEAL   = "#0f766e"
TEAL_L = "#e3f1ef"
BLUE   = "#2563eb"
BLUE_L = "#e8effc"
SLATE  = "#475569"
GREY_L = "#eef2f7"
WHITE  = "#ffffff"
GOLD   = "#b45309"
GOLD_L = "#fbeee0"

DOMAIN_COLORS = {
    "retail": "#2563eb", "hr": "#0f766e", "finance": "#7c3aed",
    "marketing": "#db2777", "inventory": "#ca8a04", "staging": "#64748b",
    "analytics": "#0891b2",
}

fig, ax = plt.subplots(figsize=(14.5, 8.4), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
ax.axis("off")
fig.patch.set_facecolor("white")


def box(x, y, w, h, title="", sub="", fc=WHITE, ec=NAVY, tc=NAVY,
        ts=11, ss=8, bold=True, round_size=0.9, lw=1.4, title_dy=None):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0.02,rounding_size={round_size}",
                       linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2)
    ax.add_patch(p)
    if title:
        cy = y + h / 2 if not sub else y + h * 0.62
        if title_dy is not None:
            cy = y + h - title_dy
        ax.text(x + w / 2, cy, title, ha="center", va="center",
                fontsize=ts, color=tc, fontweight="bold" if bold else "normal",
                zorder=3)
    if sub:
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center",
                fontsize=ss, color=SLATE, zorder=3)


def arrow(x1, y1, x2, y2, color=NAVY, label="", lx=None, ly=None,
          ls="-", lw=2.0, mut=18, label_size=7.5, label_color=None):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                        mutation_scale=mut, linewidth=lw, color=color,
                        linestyle=ls, zorder=4,
                        connectionstyle="arc3,rad=0")
    ax.add_patch(a)
    if label:
        ax.text(lx if lx is not None else (x1 + x2) / 2,
                ly if ly is not None else (y1 + y2) / 2 + 1.2,
                label, ha="center", va="center", fontsize=label_size,
                color=label_color or color, style="italic", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


# ---- marco Host ----
host = FancyBboxPatch((1.2, 1.2), 97.6, 57.4,
                      boxstyle="round,pad=0.02,rounding_size=1.2",
                      linewidth=1.6, edgecolor="#94a3b8", facecolor="#f8fafc",
                      linestyle=(0, (6, 4)), zorder=1)
ax.add_patch(host)
ax.text(3.2, 57.0,
        "Host: Windows 11 + WSL2 (Ubuntu 26.04)  ·  Docker Compose — proyecto  data-governance-lab  ·  red  app_net",
        ha="left", va="center", fontsize=9.5, color=SLATE, fontweight="bold")

# ---- titulos de columna ----
ax.text(14, 52.5, "FUENTES DE DATOS", ha="center", fontsize=10.5, color=NAVY, fontweight="bold")
ax.text(46.5, 52.5, "PLATAFORMA — OpenMetadata 1.13.1", ha="center", fontsize=10.5, color=NAVY, fontweight="bold")
ax.text(81, 52.5, "GOBIERNO DE DATOS", ha="center", fontsize=10.5, color=NAVY, fontweight="bold")

# ---- Fuentes: Postgres con 7 dominios ----
box(4, 11, 20, 39, fc=TEAL_L, ec=TEAL, round_size=1.0)
ax.text(14, 47.6, "sample-postgres", ha="center", fontsize=11.5, color=TEAL, fontweight="bold")
ax.text(14, 45.4, "PostgreSQL 16  ·  ~46k filas", ha="center", fontsize=7.6, color=SLATE)

domains = [
    ("retail", "clientes, ordenes, productos"),
    ("hr", "800 empleados · PII"),
    ("finance", "1.5k facturas · 6k txn"),
    ("marketing", "15k eventos · jsonb"),
    ("inventory", "stock · proveedores"),
    ("staging", "crudos · particionada"),
    ("analytics", "vistas + matviews"),
]
cy = 43.0
for name, desc in domains:
    c = DOMAIN_COLORS[name]
    box(5.5, cy - 2.0, 17, 3.7, fc="white", ec=c, round_size=0.5, lw=1.2)
    ax.text(6.4, cy + 0.55, name, ha="left", va="center", fontsize=8.6, color=c, fontweight="bold")
    ax.text(6.4, cy - 1.0, desc, ha="left", va="center", fontsize=6.3, color=SLATE)
    cy -= 4.55

# ---- OpenMetadata plataforma ----
box(33, 11, 27, 39, fc=GREY_L, ec=NAVY2, round_size=1.0)
box(35, 41.5, 23, 6.2, "OpenMetadata Server", "REST API + UI  ·  puerto 8585", fc=BLUE_L, ec=BLUE, tc=BLUE, ts=10, ss=7)
box(35, 32.5, 23, 6.2, "Ingestion (Airflow)", "metadata · profiler · classify (PII)", fc="white", ec=NAVY2, ts=10, ss=7)
box(35, 22.5, 11, 6.2, "MySQL", "metadata store", fc="white", ec=SLATE, tc=SLATE, ts=9, ss=6.3)
box(47, 22.5, 11, 6.2, "Elasticsearch", "indice de busqueda", fc="white", ec=SLATE, tc=SLATE, ts=9, ss=6.3)
ax.text(46.5, 15.5, "workflows de ingesta reproducibles\n(openmetadata/ingestion/run-ingestion.sh)",
        ha="center", va="center", fontsize=6.8, color=SLATE, style="italic")

# conexiones internas server<->almacen/busqueda
arrow(43, 41.5, 41, 28.9, color=SLATE, lw=1.2, mut=12)
arrow(50, 41.5, 52, 28.9, color=SLATE, lw=1.2, mut=12)

# ---- Gobierno / salidas ----
box(64, 11, 32, 39, fc="white", ec="#cbd5e1", round_size=1.0, lw=1.2)
outs = [
    (66, 41.5, 14, 6.5, "7 Domains", "un dominio por esquema", TEAL, TEAL_L),
    (81.5, 41.5, 13, 6.5, "Clasificacion PII", "Sensitive / NonSensitive", GOLD, GOLD_L),
    (66, 32.5, 14, 6.5, "Linaje", "cross-esquema (vistas/mv)", BLUE, BLUE_L),
    (81.5, 32.5, 13, 6.5, "Data Quality", "perfilado por columna", "#7c3aed", "#efe8fc"),
]
for x, y, w, h, t, s, c, fcl in outs:
    box(x, y, w, h, t, s, fc=fcl, ec=c, tc=c, ts=9.3, ss=6.4)
box(66, 22.5, 28.5, 6.5, "UI OpenMetadata  ·  http://localhost:8585", "explora catalogo, dominios, linaje y calidad",
    fc=NAVY, ec=NAVY, tc="white", ts=9.2, ss=6.6)
ax.text(66, 17.6, "Usuario", ha="left", va="center", fontsize=8, color=NAVY, fontweight="bold")
arrow(70, 18.2, 74, 22.3, color=NAVY, lw=1.4, mut=13)

# ---- Data contracts band ----
box(4, 3.2, 92, 5.4, fc=NAVY2, ec=NAVY2, round_size=0.9)
ax.text(50, 6.7, "datacontract-cli   ·   Data Contract Specification  →  ODCS (Open Data Contract Standard)",
        ha="center", va="center", fontsize=9.6, color="white", fontweight="bold")
ax.text(50, 4.6, "test de esquema y reglas de calidad contra PostgreSQL — detecta datos que violan el contrato (emails nulos, precio negativo)",
        ha="center", va="center", fontsize=7.4, color="#cbd5e1")

# ---- flujos principales ----
arrow(35, 34.5, 24.3, 34.5, color=NAVY, lw=2.2,
      label="extrae metadata · perfila · detecta PII", ly=36.0, label_size=7.2)
arrow(60, 44.6, 64, 44.6, color=BLUE, lw=2.2, label="cataloga / publica", ly=46.2, label_color=BLUE, label_size=7.2)
arrow(14, 8.6, 14, 11, color=TEAL, lw=2.0, label="valida", lx=17.5, ly=9.9, label_color=TEAL, label_size=7.2)

ax.text(50, 0.6, "Alternativa open source a Collibra  ·  data contracts · data quality · data lineage · data governance",
        ha="center", va="center", fontsize=8, color=SLATE, style="italic")

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.15)
print("escrito:", os.path.normpath(OUT))
