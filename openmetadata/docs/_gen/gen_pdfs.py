#!/usr/bin/env python3
"""Genera executive-summary.pdf y technical-documentation.pdf con weasyprint."""
import os
from weasyprint import HTML

HERE = os.path.dirname(__file__)
DOCS = os.path.normpath(os.path.join(HERE, ".."))
PNG = os.path.join(DOCS, "architecture.png")
DATE = "2 de julio de 2026"
AUTHOR = "Fuad Oñate"

CSS = """
@page {
  size: A4; margin: 20mm 18mm 18mm 18mm;
  @bottom-center { content: "data-governance-lab"; font-size: 8pt; color: #94a3b8; }
  @bottom-right  { content: "Pag. " counter(page) " / " counter(pages); font-size: 8pt; color: #94a3b8; }
}
@page :first { margin: 0; }
* { box-sizing: border-box; }
body { font-family: "DejaVu Sans", system-ui, sans-serif; color: #1f2937; font-size: 10.5pt; line-height: 1.5; }
.cover { height: 297mm; background: linear-gradient(150deg, #16233a 0%, #22314f 55%, #0f766e 130%); color: white; padding: 42mm 24mm; }
.cover .kicker { font-size: 11pt; letter-spacing: 3px; text-transform: uppercase; color: #7dd3c8; font-weight: 700; }
.cover h1 { font-size: 30pt; line-height: 1.15; margin: 14mm 0 6mm 0; font-weight: 800; }
.cover .sub { font-size: 13pt; color: #cbd5e1; max-width: 150mm; }
.cover .meta { position: absolute; bottom: 26mm; font-size: 10.5pt; color: #cbd5e1; }
.cover .tags { margin-top: 10mm; font-size: 10pt; color: #7dd3c8; }
.cover .pill { display:inline-block; border:1px solid #7dd3c8; border-radius: 20px; padding: 3px 12px; margin: 3px 6px 3px 0; }
h2 { color: #16233a; font-size: 15pt; border-bottom: 2px solid #0f766e; padding-bottom: 3px; margin-top: 12mm; }
h3 { color: #0f766e; font-size: 12pt; margin-top: 7mm; margin-bottom: 2mm; }
p { margin: 2mm 0; }
ul { margin: 2mm 0 2mm 0; padding-left: 6mm; }
li { margin: 1.4mm 0; }
strong { color: #16233a; }
table { width: 100%; border-collapse: collapse; margin: 3mm 0; font-size: 9.3pt; }
th { background: #16233a; color: white; text-align: left; padding: 5px 7px; font-weight: 700; }
td { border-bottom: 1px solid #e2e8f0; padding: 5px 7px; vertical-align: top; }
tr:nth-child(even) td { background: #f8fafc; }
.callout { background: #e3f1ef; border-left: 4px solid #0f766e; padding: 4mm 5mm; margin: 4mm 0; border-radius: 4px; font-size: 10pt; }
.warn { background: #fbeee0; border-left: 4px solid #b45309; padding: 4mm 5mm; margin: 4mm 0; border-radius: 4px; font-size: 9.6pt; }
code { background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 3px; padding: 0 4px; font-family: "DejaVu Sans Mono", monospace; font-size: 8.8pt; color: #0f766e; }
pre { background: #16233a; color: #e2e8f0; border-radius: 6px; padding: 4mm 5mm; font-family: "DejaVu Sans Mono", monospace; font-size: 8.4pt; line-height: 1.45; overflow-x: hidden; white-space: pre-wrap; }
.arch { width: 100%; border: 1px solid #e2e8f0; border-radius: 6px; margin: 3mm 0; }
.kpis { display: flex; gap: 4mm; margin: 4mm 0; }
.kpi { flex: 1; background: #f8fafc; border: 1px solid #e2e8f0; border-top: 3px solid #0f766e; border-radius: 6px; padding: 4mm; text-align: center; }
.kpi .n { font-size: 19pt; font-weight: 800; color: #16233a; }
.kpi .l { font-size: 8pt; color: #64748b; text-transform: uppercase; letter-spacing: 1px; }
.small { font-size: 9pt; color: #64748b; }
"""

def cover(kicker, title, sub, doctype):
    return f"""
    <div class="cover">
      <div class="kicker">{kicker}</div>
      <h1>{title}</h1>
      <div class="sub">{sub}</div>
      <div class="tags">
        <span class="pill">data contracts</span>
        <span class="pill">data quality</span>
        <span class="pill">data lineage</span>
        <span class="pill">data governance</span>
      </div>
      <div class="meta">
        <strong style="color:white">{doctype}</strong><br>
        Proyecto: data-governance-lab &nbsp;·&nbsp; Alternativa open source a Collibra<br>
        {AUTHOR} &nbsp;·&nbsp; {DATE} &nbsp;·&nbsp; github.com/fuadonates/data-governance-lab
      </div>
    </div>"""


EXEC = cover(
    "Resumen ejecutivo",
    "Gobierno de datos con herramientas open source",
    "Un laboratorio funcional que reemplaza las capacidades centrales de Collibra "
    "(catalogo, linaje, calidad y contratos de datos) con software libre, ejecutable "
    "por completo en un entorno local.",
    "Resumen ejecutivo",
) + """
<h2>1. Contexto y problema</h2>
<p>Las plataformas comerciales de gobierno de datos como <strong>Collibra</strong> ofrecen
catalogo, linaje, calidad y politicas, pero con un costo de licenciamiento elevado y un modelo
cerrado. Para aprender, prototipar o gobernar iniciativas pequenas y medianas, ese costo es una
barrera. La pregunta que responde este proyecto es: <em>¿se pueden cubrir los cuatro pilares del
gobierno de datos — data contracts, data quality, data lineage y data governance — con
herramientas open source, gratuitas y auto-hospedadas?</em></p>

<h2>2. Solucion propuesta</h2>
<p>Se construyo un laboratorio reproducible basado en <strong>OpenMetadata</strong> como plataforma
central de catalogo, gobierno y linaje, complementado con <strong>datacontract-cli</strong> para
contratos de datos en el estandar <strong>ODCS</strong>. Todo corre sobre Docker Compose en WSL2,
sin dependencias en la nube y sin costo de licencias.</p>

<div class="kpis">
  <div class="kpi"><div class="n">7</div><div class="l">Dominios</div></div>
  <div class="kpi"><div class="n">29</div><div class="l">Assets catalogados</div></div>
  <div class="kpi"><div class="n">~46k</div><div class="l">Filas de muestra</div></div>
  <div class="kpi"><div class="n">$0</div><div class="l">Licencias</div></div>
</div>

<h2>3. Que se construyo</h2>
<ul>
  <li><strong>Catalogo y gobierno:</strong> OpenMetadata 1.13.1 con 7 dominios de negocio,
      cada uno mapeado a un esquema (retail, hr, finance, marketing, inventory, staging, analytics).</li>
  <li><strong>Clasificacion PII automatica:</strong> columnas como email, RUT y salario etiquetadas
      como sensibles sin intervencion manual.</li>
  <li><strong>Linaje:</strong> trazabilidad columna a columna entre esquemas mediante vistas y
      materialized views que cruzan dominios.</li>
  <li><strong>Calidad de datos:</strong> perfilado por columna (nulos, unicidad, rangos) mas
      reglas de contrato que se ejecutan contra la base.</li>
  <li><strong>Contratos de datos:</strong> un contrato del dominio retail exportado a ODCS que,
      al probarse, <strong>detecta datos que violan lo acordado</strong> (emails nulos, precio negativo).</li>
</ul>

<h2>4. Valor y beneficios</h2>
<table>
  <tr><th>Capacidad (equivalente Collibra)</th><th>Herramienta open source</th><th>Estado</th></tr>
  <tr><td>Data Catalog + Business Glossary</td><td>OpenMetadata</td><td>Operativo</td></tr>
  <tr><td>Data Lineage</td><td>OpenMetadata (columna a columna)</td><td>Operativo</td></tr>
  <tr><td>Data Quality &amp; Profiling</td><td>OpenMetadata + datacontract-cli</td><td>Operativo</td></tr>
  <tr><td>Data Contracts / Policies</td><td>datacontract-cli (ODCS)</td><td>Operativo</td></tr>
  <tr><td>Domains &amp; Data Products</td><td>OpenMetadata Domains</td><td>Operativo</td></tr>
</table>
<p class="small">El costo se reduce a infraestructura de computo; no hay licenciamiento. Todo el
lab es codigo versionado y reproducible con un comando.</p>

<h2>5. Proximos pasos</h2>
<ul>
  <li>Ampliar los contratos de datos a los dominios hr y finance, y publicarlos dentro de OpenMetadata.</li>
  <li>Incorporar Soda Core para checks de calidad declarativos adicionales.</li>
  <li>Anadir linaje de pipelines (OpenLineage/Marquez) cuando se sumen procesos de transformacion.</li>
</ul>
"""

TECH = cover(
    "Documentacion tecnica",
    "data-governance-lab — Documentacion tecnica",
    "Arquitectura, componentes, modelo de datos, workflows de ingesta, gobierno y "
    "contratos de datos. Guia de reproduccion de extremo a extremo.",
    "Documentacion tecnica",
) + f"""
<h2>1. Resumen</h2>
<p>Laboratorio de gobierno de datos que integra <strong>OpenMetadata 1.13.1</strong> (catalogo,
gobierno, linaje y calidad) con <strong>datacontract-cli</strong> (contratos de datos en formato
ODCS) sobre una fuente PostgreSQL de muestra con 7 esquemas. Orquestado con Docker Compose en
WSL2 (Ubuntu 26.04). Repositorio: <code>github.com/fuadonates/data-governance-lab</code>.</p>

<h2>2. Arquitectura</h2>
<img class="arch" src="file://{PNG}" alt="Arquitectura del lab">
<p>El Compose raiz usa <code>include:</code> para traer el Compose oficial de OpenMetadata sin
modificarlo, y anade el servicio <code>sample-postgres</code> en la misma red <code>app_net</code>.
La ingesta de OpenMetadata alcanza la base por nombre de servicio
(<code>sample-postgres:5432</code>), no por localhost.</p>

<h2>3. Componentes y versiones</h2>
<table>
  <tr><th>Componente</th><th>Version</th><th>Rol</th></tr>
  <tr><td>OpenMetadata</td><td>1.13.1</td><td>Catalogo, gobierno, linaje, calidad, UI (:8585)</td></tr>
  <tr><td>MySQL</td><td>(imagen oficial OM)</td><td>Almacen de metadata de OpenMetadata</td></tr>
  <tr><td>Elasticsearch</td><td>(imagen oficial OM)</td><td>Indice de busqueda del catalogo</td></tr>
  <tr><td>Airflow (ingestion)</td><td>(imagen oficial OM)</td><td>Ejecuta workflows metadata/profiler/classify</td></tr>
  <tr><td>PostgreSQL</td><td>16</td><td>Fuente de datos de muestra (7 esquemas)</td></tr>
  <tr><td>datacontract-cli</td><td>1.0.9</td><td>Contratos de datos (Data Contract Spec + ODCS)</td></tr>
</table>

<h3>Red y puertos</h3>
<table>
  <tr><th>Puerto (host)</th><th>Servicio</th></tr>
  <tr><td>8585</td><td>UI y API de OpenMetadata</td></tr>
  <tr><td>5434 &rarr; 5432</td><td>PostgreSQL de muestra (retaildb)</td></tr>
</table>
<p class="small">Nota: para levantar OpenMetadata se detiene un contenedor previo que ocupaba el
puerto 3306; se reactiva con <code>docker start almanaq-mysql</code> cuando se necesite.</p>

<h2>4. Fuente de datos: 7 dominios</h2>
<p>Base <code>retaildb</code>, ~46.000 filas, con objetos variados (tablas, vistas, materialized
views, enums, funciones/procedimientos y una tabla particionada) y problemas de calidad plantados
a proposito para ejercitar el gobierno.</p>
<table>
  <tr><th>Esquema / Dominio</th><th>Objetos destacados</th><th>PII</th></tr>
  <tr><td>retail</td><td>customers, orders, order_items, products, payments</td><td>email, telefono</td></tr>
  <tr><td>hr</td><td>800 empleados, enum employment_status, vista, cuentas bancarias</td><td>RUT, salario, IBAN</td></tr>
  <tr><td>finance</td><td>1.5k facturas, 6k transacciones, funcion, materialized view</td><td>-</td></tr>
  <tr><td>marketing</td><td>3k leads, 15k email_events (jsonb, uuid), enum channel</td><td>email, nombre</td></tr>
  <tr><td>inventory</td><td>proveedores, bodegas, stock, ordenes de compra</td><td>contacto</td></tr>
  <tr><td>staging</td><td>datos crudos + tabla particionada raw_web_events (20k, 7 particiones)</td><td>-</td></tr>
  <tr><td>analytics</td><td>vistas cross-dominio + materialized view mv_customer_360 + procedimiento</td><td>-</td></tr>
</table>

<h2>5. Ingesta</h2>
<p>Tres workflows reproducibles, orquestados por <code>openmetadata/ingestion/run-ingestion.sh</code>,
que obtiene un token de admin e inyecta el JWT en los YAML antes de ejecutarlos:</p>
<ul>
  <li><strong>metadata</strong> (<code>metadata ingest</code>): cataloga esquemas, tablas, columnas y vistas.</li>
  <li><strong>profiler</strong> (<code>metadata profile</code>): metricas de calidad por columna.</li>
  <li><strong>classify</strong> (<code>metadata classify</code>): datos de muestra y deteccion/etiquetado de PII.</li>
</ul>
<div class="warn"><strong>Gotchas de OpenMetadata 1.13:</strong> en el profiler, los parametros
<code>generateSampleData</code> y <code>processPiiSensitive</code> se movieron al workflow de
Auto Classification (<code>classify</code>), que ademas requiere un bloque
<code>processor: orm-profiler</code> o falla al inicializar. Los YAML copiados al contenedor de
ingesta necesitan <code>chmod 644</code> porque el comando corre como usuario <code>airflow</code>.</div>

<h2>6. Gobierno</h2>
<p>El script <code>openmetadata/governance/setup-domains.py</code> (solo libreria estandar) crea 7
Domains — uno por esquema — y asigna los 29 assets via <code>PATCH /domains</code>. Ademas del
catalogo, el gobierno incluye clasificacion PII automatica, linaje columna a columna entre
esquemas y perfiles de calidad por columna.</p>

<h2>7. Data contracts</h2>
<p>En <code>data-contracts/</code>, el contrato <code>retail.datacontract.yaml</code> (Data Contract
Specification 1.1.0) define el esquema esperado y reglas de calidad, y se exporta a
<strong>ODCS</strong> (apiVersion v3.1.0) y a HTML. La prueba se ejecuta contra la base:</p>
<pre>export DATACONTRACT_POSTGRES_USERNAME=retail DATACONTRACT_POSTGRES_PASSWORD=retail
datacontract test data-contracts/retail.datacontract.yaml</pre>
<div class="callout">El test <strong>falla a proposito</strong>: detecta 2 emails nulos y 1 precio
negativo en los datos de muestra. Esa es justamente la funcion de un data contract: sorprender los
datos que violan lo acordado antes de que lleguen a consumo.</div>
<div class="warn"><strong>Instalacion:</strong>
<code>uv tool install 'datacontract-cli[postgres]' --with psycopg2-binary --with packaging</code>.
El backend usa <code>ibis.postgres</code>, que necesita <code>psycopg2</code> (no psycopg v3) y
<code>packaging</code>; ninguno viene con el extra por defecto.</div>

<h2>8. Reproduccion de extremo a extremo</h2>
<pre>cd ~/Documents/data-governance-lab
docker compose up -d                              # OpenMetadata + Postgres
./openmetadata/ingestion/run-ingestion.sh         # catalogo + perfilado + PII
python3 openmetadata/governance/setup-domains.py  # 7 Domains
./data-contracts/test.sh                           # prueba del contrato</pre>

<h2>9. Roadmap</h2>
<ul>
  <li>Checks de calidad con Soda Core (<code>sample-source/quality/</code>).</li>
  <li>Extender contratos a hr y finance; publicarlos en OpenMetadata.</li>
  <li>Linaje de pipelines con OpenLineage/Marquez (opcional).</li>
</ul>
"""

def build(name, body):
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
    out = os.path.join(DOCS, name)
    HTML(string=html, base_url=DOCS).write_pdf(out)
    print("escrito:", out)

build("executive-summary.pdf", EXEC)
build("technical-documentation.pdf", TECH)
