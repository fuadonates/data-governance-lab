#!/usr/bin/env python3
"""Genera data-governance-lab.pptx (resumen ejecutivo + doc tecnica + arquitectura)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(__file__)
DOCS = os.path.normpath(os.path.join(HERE, ".."))
PNG = os.path.join(DOCS, "architecture.png")
OUT = os.path.join(DOCS, "data-governance-lab.pptx")

NAVY  = RGBColor(0x16, 0x23, 0x3A)
NAVY2 = RGBColor(0x22, 0x31, 0x4F)
TEAL  = RGBColor(0x0F, 0x76, 0x6E)
TEALL = RGBColor(0x7D, 0xD3, 0xC8)
SLATE = RGBColor(0x47, 0x55, 0x69)
GREY  = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE  = RGBColor(0x25, 0x63, 0xEB)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def _set(tf_para, text, size, color, bold=False, italic=False, align=None):
    tf_para.text = text
    r = tf_para.runs[0]
    r.font.size = Pt(size); r.font.color.rgb = color
    r.font.bold = bold; r.font.italic = italic
    if align is not None:
        tf_para.alignment = align


def rect(slide, x, y, w, h, fill, line=None):
    from pptx.enum.shapes import MSO_SHAPE
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line; sp.line.width = Pt(1)
    sp.shadow.inherit = False
    return sp


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    return tf


def header(slide, title, kicker=None):
    rect(slide, 0, 0, SW, Inches(1.15), NAVY)
    rect(slide, 0, Inches(1.15), SW, Inches(0.06), TEAL)
    tf = textbox(slide, Inches(0.6), Inches(0.12), Inches(12), Inches(1.0),
                 anchor=MSO_ANCHOR.MIDDLE)
    if kicker:
        p = tf.paragraphs[0]; _set(p, kicker.upper(), 11, TEALL, bold=True)
        p2 = tf.add_paragraph(); _set(p2, title, 24, WHITE, bold=True)
    else:
        _set(tf.paragraphs[0], title, 26, WHITE, bold=True)


def bullets(slide, items, x=Inches(0.7), y=Inches(1.7), w=Inches(12), h=Inches(5.2),
            size=16, gap=8):
    tf = textbox(slide, x, y, w, h)
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        if isinstance(it, tuple):
            head, rest = it
            p.text = ""
            r1 = p.add_run(); r1.text = head + "  "
            r1.font.bold = True; r1.font.size = Pt(size); r1.font.color.rgb = NAVY
            r2 = p.add_run(); r2.text = rest
            r2.font.size = Pt(size); r2.font.color.rgb = SLATE
        else:
            _set(p, it, size, SLATE)
        p.level = 0
    return tf


def kpi_row(slide, kpis, y=Inches(5.4)):
    n = len(kpis); margin = Inches(0.7); gap = Inches(0.3)
    total_w = SW - 2 * margin - gap * (n - 1)
    cw = int(total_w / n); ch = Inches(1.4)
    x = margin
    for num, lab in kpis:
        card = rect(slide, x, y, cw, ch, LIGHT)
        rect(slide, x, y, cw, Inches(0.08), TEAL)
        tf = textbox(slide, x, y + Inches(0.18), cw, ch - Inches(0.2),
                     anchor=MSO_ANCHOR.MIDDLE)
        _set(tf.paragraphs[0], num, 30, NAVY, bold=True, align=PP_ALIGN.CENTER)
        p = tf.add_paragraph(); _set(p, lab.upper(), 10, GREY, align=PP_ALIGN.CENTER)
        x += cw + gap


def make_table(slide, rows, x, y, w, h, col_w=None, header_size=12, body_size=11):
    nr = len(rows); nc = len(rows[0])
    gtbl = slide.shapes.add_table(nr, nc, x, y, w, h).table
    gtbl.first_row = True
    if col_w:
        for i, cw in enumerate(col_w):
            gtbl.columns[i].width = cw
    for ci in range(nc):
        c = gtbl.cell(0, ci); c.fill.solid(); c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]; _set(p, str(rows[0][ci]), header_size, WHITE, bold=True)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
    for ri in range(1, nr):
        for ci in range(nc):
            c = gtbl.cell(ri, ci); c.fill.solid()
            c.fill.fore_color.rgb = WHITE if ri % 2 else LIGHT
            p = c.text_frame.paragraphs[0]; _set(p, str(rows[ri][ci]), body_size, SLATE)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    return gtbl


# ---------- 1. Portada ----------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, Inches(5.05), SW, Inches(0.06), TEAL)
tf = textbox(s, Inches(0.9), Inches(1.5), Inches(11.5), Inches(3.2))
_set(tf.paragraphs[0], "GOBIERNO DE DATOS OPEN SOURCE", 14, TEALL, bold=True)
p = tf.add_paragraph(); _set(p, "data-governance-lab", 44, WHITE, bold=True)
p = tf.add_paragraph(); p.space_before = Pt(10)
_set(p, "Catalogo, linaje, calidad y contratos de datos como alternativa a Collibra",
     18, RGBColor(0xCB, 0xD5, 0xE1))
tf2 = textbox(s, Inches(0.9), Inches(5.3), Inches(11.5), Inches(1.6))
_set(tf2.paragraphs[0], "Resumen ejecutivo  ·  Documentacion tecnica  ·  Arquitectura", 15, TEALL, bold=True)
p = tf2.add_paragraph(); p.space_before = Pt(8)
_set(p, "Fuad Oñate   ·   2 de julio de 2026   ·   github.com/fuadonates/data-governance-lab",
     13, RGBColor(0xCB, 0xD5, 0xE1))

# ---------- 2. Resumen ejecutivo ----------
s = prs.slides.add_slide(BLANK)
header(s, "El problema y la solucion", "Resumen ejecutivo")
bullets(s, [
    ("Problema:", "las plataformas comerciales de gobierno de datos (Collibra) tienen "
     "licenciamiento caro y modelo cerrado; una barrera para aprender o gobernar a pequena escala."),
    ("Solucion:", "un laboratorio reproducible con OpenMetadata (catalogo, gobierno, linaje, "
     "calidad) + datacontract-cli (contratos en estandar ODCS), 100% open source y auto-hospedado."),
    ("Alcance:", "cubre los cuatro pilares — data contracts, data quality, data lineage y "
     "data governance — sobre Docker Compose en WSL2, sin nube y sin costo de licencias."),
], y=Inches(1.7), h=Inches(3.2), size=17, gap=12)
kpi_row(s, [("7", "Dominios"), ("29", "Assets"), ("~46k", "Filas"), ("$0", "Licencias")])

# ---------- 3. Arquitectura ----------
s = prs.slides.add_slide(BLANK)
header(s, "Arquitectura del laboratorio", "Arquitectura")
from PIL import Image
iw, ih = Image.open(PNG).size
maxw, maxh = Inches(12.4), Inches(5.5)
scale = min(maxw / iw, maxh / ih)
pw, ph = int(iw * scale), int(ih * scale)
s.shapes.add_picture(PNG, int((SW - pw) / 2), Inches(1.5), pw, ph)
tf = textbox(s, Inches(0.7), Inches(7.0), Inches(12), Inches(0.4))
_set(tf.paragraphs[0], "OpenMetadata (oficial, via include:) + Postgres de muestra en la red app_net; "
     "la ingesta accede por sample-postgres:5432.", 11, GREY, italic=True, align=PP_ALIGN.CENTER)

# ---------- 4. Componentes ----------
s = prs.slides.add_slide(BLANK)
header(s, "Componentes y stack tecnico", "Documentacion tecnica")
make_table(s, [
    ["Componente", "Version", "Rol"],
    ["OpenMetadata", "1.13.1", "Catalogo, gobierno, linaje, calidad, UI (:8585)"],
    ["MySQL", "imagen oficial OM", "Almacen de metadata de OpenMetadata"],
    ["Elasticsearch", "imagen oficial OM", "Indice de busqueda del catalogo"],
    ["Airflow (ingestion)", "imagen oficial OM", "Workflows metadata / profiler / classify"],
    ["PostgreSQL", "16", "Fuente de datos de muestra (7 esquemas)"],
    ["datacontract-cli", "1.0.9", "Contratos de datos (Data Contract Spec + ODCS)"],
], Inches(0.7), Inches(1.6), Inches(12), Inches(3.6),
   col_w=[Inches(3.2), Inches(3.0), Inches(5.8)])
tf = textbox(s, Inches(0.7), Inches(5.5), Inches(12), Inches(1.4))
_set(tf.paragraphs[0], "Puertos: 8585 (UI/API OpenMetadata) · 5434→5432 (Postgres retaildb)", 13, NAVY, bold=True)
p = tf.add_paragraph(); p.space_before = Pt(6)
_set(p, "El Compose raiz usa include: para traer el Compose oficial sin modificarlo y anade el "
     "Postgres en la misma red app_net.", 12, SLATE)

# ---------- 5. Dominios y dataset ----------
s = prs.slides.add_slide(BLANK)
header(s, "7 dominios · ~46k filas · objetos variados", "Modelo de datos")
make_table(s, [
    ["Dominio", "Objetos destacados", "PII"],
    ["retail", "customers, orders, products, payments", "email, telefono"],
    ["hr", "800 empleados, enum, vista, cuentas bancarias", "RUT, salario, IBAN"],
    ["finance", "1.5k facturas, 6k txn, funcion, matview", "-"],
    ["marketing", "3k leads, 15k eventos (jsonb, uuid), enum", "email, nombre"],
    ["inventory", "proveedores, bodegas, stock, ordenes", "contacto"],
    ["staging", "crudos + tabla particionada (20k, 7 part.)", "-"],
    ["analytics", "vistas cross-dominio + matview + procedimiento", "-"],
], Inches(0.7), Inches(1.55), Inches(12), Inches(4.0),
   col_w=[Inches(2.3), Inches(6.9), Inches(2.8)], body_size=11)
tf = textbox(s, Inches(0.7), Inches(6.0), Inches(12), Inches(1.0))
_set(tf.paragraphs[0], "Incluye tablas, vistas, materialized views, enums, funciones/procedimientos "
     "y una tabla particionada, con problemas de calidad plantados a proposito.", 12, SLATE, italic=True)

# ---------- 6. Ingesta y gobierno ----------
s = prs.slides.add_slide(BLANK)
header(s, "Ingesta y gobierno", "Documentacion tecnica")
bullets(s, [
    ("metadata:", "cataloga esquemas, tablas, columnas y vistas (metadata ingest)."),
    ("profiler:", "metricas de calidad por columna — nulos, unicidad, rangos (metadata profile)."),
    ("classify:", "datos de muestra + deteccion y etiquetado automatico de PII (metadata classify)."),
    ("Domains:", "7 dominios (uno por esquema) con 29 assets asignados via API."),
    ("Linaje:", "columna a columna entre esquemas mediante vistas y materialized views."),
    ("Reproducible:", "run-ingestion.sh obtiene el token, inyecta el JWT y corre las 3 fases."),
], y=Inches(1.7), h=Inches(5.0), size=16, gap=12)

# ---------- 7. Data contracts ----------
s = prs.slides.add_slide(BLANK)
header(s, "Contratos de datos (ODCS)", "Data contracts")
bullets(s, [
    ("Contrato:", "retail.datacontract.yaml (Data Contract Specification 1.1.0) define esquema "
     "esperado y reglas de calidad."),
    ("Estandar:", "exportado a ODCS (Open Data Contract Standard, apiVersion v3.1.0) y a HTML navegable."),
    ("Prueba:", "datacontract test se ejecuta contra el Postgres y valida esquema + calidad."),
], y=Inches(1.7), h=Inches(2.6), size=17, gap=12)
box = rect(s, Inches(0.7), Inches(4.5), Inches(12), Inches(1.7), RGBColor(0xE3, 0xF1, 0xEF))
rect(s, Inches(0.7), Inches(4.5), Inches(0.12), Inches(1.7), TEAL)
tf = textbox(s, Inches(1.0), Inches(4.65), Inches(11.5), Inches(1.4), anchor=MSO_ANCHOR.MIDDLE)
_set(tf.paragraphs[0], "El test FALLA a proposito", 16, TEAL, bold=True)
p = tf.add_paragraph(); p.space_before = Pt(4)
_set(p, "Detecta 2 emails nulos y 1 precio negativo en los datos de muestra: esa es justamente la "
     "funcion de un data contract — sorprender los datos que violan lo acordado antes del consumo.",
     13, SLATE)

# ---------- 8. Roadmap ----------
s = prs.slides.add_slide(BLANK)
header(s, "Estado y proximos pasos", "Roadmap")
bullets(s, [
    ("Listo:", "OpenMetadata + 7 dominios, ingesta reproducible, clasificacion PII, linaje y perfilado."),
    ("Listo:", "Contrato de datos del dominio retail (Data Contract Spec + ODCS) con prueba contra la base."),
    ("Siguiente:", "checks de calidad con Soda Core (sample-source/quality/)."),
    ("Siguiente:", "extender contratos a hr y finance; publicarlos dentro de OpenMetadata."),
    ("Opcional:", "linaje de pipelines con OpenLineage / Marquez cuando se sumen transformaciones."),
], y=Inches(1.7), h=Inches(4.6), size=17, gap=14)

# ---------- 9. Cierre ----------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, Inches(0.9), Inches(3.0), Inches(2.2), Inches(0.08), TEAL)
tf = textbox(s, Inches(0.9), Inches(3.2), Inches(11.5), Inches(2.0))
_set(tf.paragraphs[0], "Gobierno de datos, gratis y reproducible.", 30, WHITE, bold=True)
p = tf.add_paragraph(); p.space_before = Pt(10)
_set(p, "github.com/fuadonates/data-governance-lab", 16, TEALL)
p = tf.add_paragraph(); p.space_before = Pt(4)
_set(p, "Fuad Oñate  ·  2 de julio de 2026", 13, RGBColor(0xCB, 0xD5, 0xE1))

prs.save(OUT)
print("escrito:", OUT, "-", len(prs.slides._sldIdLst), "slides")
