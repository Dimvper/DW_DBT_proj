"""One-shot: create the Metabase admin and connect the warehouse. Safe to re-run."""
import json, os, re, time, urllib.error, urllib.request

B = os.environ.get("MB_URL", "http://metabase:3000") + "/api"
EMAIL, PWD = os.environ["MB_ADMIN_EMAIL"], os.environ["MB_ADMIN_PASSWORD"]
WAREHOUSE = {"engine": "postgres", "name": "ENCOMENDAS (dbt)", "is_full_sync": True,
             "details": {"host": "postgres", "port": 5432, "dbname": os.environ["POSTGRES_DB"],
                         "user": "metabase_ro", "password": os.environ["MB_RO_PASSWORD"],  # read-only role
                         "ssl": False, "schema-filters-type": "inclusion", "schema-filters-patterns": "dw_dbt"}}


def call(method, path, body=None, sid=None):
    req = urllib.request.Request(B + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", **({"X-Metabase-Session": sid} if sid else {})})
    body = urllib.request.urlopen(req).read()
    return json.loads(body) if body else None  # 204 No Content on PUT /setting


for _ in range(150):  # Metabase takes 1-3 min to start
    try:
        if call("GET", "/health").get("status") == "ok":
            break
    except (urllib.error.URLError, ConnectionError):
        pass
    time.sleep(2)
else:
    raise SystemExit("Metabase did not become healthy")

props = call("GET", "/session/properties")
if not props.get("has-user-setup"):
    sid = call("POST", "/setup", {"token": props["setup-token"],
                                  "user": {"first_name": "Admin", "last_name": "Encomendas", "email": EMAIL,
                                           "password": PWD, "site_name": "Encomendas DW"},
                                  "prefs": {"site_name": "Encomendas DW", "site_locale": "pt_BR", "allow_tracking": False}})["id"]
    print("admin created:", EMAIL)
else:
    sid = call("POST", "/session", {"username": EMAIL, "password": PWD})["id"]

db = next((d for d in call("GET", "/database", sid=sid)["data"] if d["name"] == WAREHOUSE["name"]), None)
if db is None:
    db = call("POST", "/database", WAREHOUSE, sid=sid)
    print("warehouse connected, id", db["id"])
else:
    print("warehouse already connected")

# Portuguese interface (Metabase only ships pt_BR) and PT-PT numbers: 1 234,5
for key, value in {"site-locale": "pt_BR", "custom-formatting": {"type/Number": {"number_separators": ", "}}}.items():
    call("PUT", f"/setting/{key}", {"value": value}, sid=sid)

# Labels shown for SQL columns in every card: table headers, chart axes and legends.
LABELS = {"factory": "Fábrica", "from_location": "Origem", "location": "Localização", "to_location": "Destino",
          "product_id": "ID do produto", "product": "Produto", "deliveries": "Entregas", "total_qty": "Quantidade total",
          "avg_days": "Tempo médio (dias)", "min_days": "Tempo mínimo (dias)", "max_days": "Tempo máximo (dias)",
          "late": "Entregas atrasadas", "late_pct": "Entregas atrasadas (%)", "delivery_days": "Tempo de entrega (dias)",
          "month": "Mês", "route": "Rota", "combination": "Combinação"}
COLUMNS = {json.dumps(["name", c], separators=(",", ":")): {"column_title": t} for c, t in LABELS.items()}

# Charts dashboard with explicit titles (the auto X-ray labels every date "Timestamp").
# (title, chart type, x column, y column, SQL); layout: two cards per row.
FROM = "dw_dbt.fact_deliveries f join dw_dbt.dim_factory fa using (factory_key) join dw_dbt.dim_product p using (product_key)"
CARDS = [
    ("Tempo médio de entrega por fábrica", "bar", "factory", "avg_days",
     f"select fa.name as factory, round(avg(f.delivery_days), 1) as avg_days from {FROM} group by 1 order by 2 desc"),
    ("Entregas atrasadas (> 7 dias) por fábrica", "bar", "factory", "late_pct",
     f"select fa.name as factory, round(100.0 * count(*) filter (where f.delivery_days > 7) / count(*), 1) as late_pct"
     f" from {FROM} group by 1 order by 2 desc"),
    ("Tempo médio de entrega por produto", "row", "product", "avg_days",
     f"select p.name as product, round(avg(f.delivery_days), 1) as avg_days from {FROM} group by 1 order by 2 desc"),
    ("Distribuição dos tempos de entrega", "bar", "delivery_days", "deliveries",
     "select delivery_days, count(*) as deliveries from dw_dbt.fact_deliveries group by 1 order by 1"),
    ("Entregas por mês", "line", "month", "deliveries",
     "select date_trunc('month', delivery_date)::date as month, count(*) as deliveries from dw_dbt.fact_deliveries group by 1 order by 1"),
    ("Tempo médio de entrega por mês", "line", "month", "avg_days",
     "select date_trunc('month', delivery_date)::date as month, round(avg(delivery_days), 1) as avg_days"
     " from dw_dbt.fact_deliveries group by 1 order by 1"),
]
def chart(display, x, ys):
    """Viz settings for a bar/row/line chart: x on one axis, columns ys as the series, Portuguese axis titles."""
    return {"graph.dimensions": [x], "graph.metrics": ys, "graph.x_axis.title_text": LABELS[x],
            **({"graph.y_axis.title_text": LABELS[ys[0]]} if len(ys) == 1 else {})}


def dashboard(name, cards, height):
    """Create dashboard `name` from (title, display, viz settings, SQL, width) cards. Cards fill rows of 24 columns."""
    if any(d["name"] == name for d in call("GET", "/dashboard", sid=sid)):
        return print(f"dashboard '{name}' already exists")  # ponytail: never updated; delete it in Metabase to rebuild
    dash = call("POST", "/dashboard", {"name": name}, sid=sid)
    dashcards, row, col = [], 0, 0
    for i, (title, display, viz, sql, width) in enumerate(cards):
        if col + width > 24:
            row, col = row + height, 0
        card = call("POST", "/card", {"name": title, "display": display, "visualization_settings": {"column_settings": COLUMNS, **viz},
                                      "dataset_query": {"type": "native", "native": {"query": sql}, "database": db["id"]}},
                    sid=sid)
        dashcards.append({"id": -1 - i, "card_id": card["id"], "row": row, "col": col, "size_x": width, "size_y": height})
        col += width
    call("PUT", f"/dashboard/{dash['id']}", {"dashcards": dashcards}, sid=sid)
    print(f"dashboard '{name}' created, id", dash["id"])


dashboard("Tempos de entrega", [(t, d, chart(d, x, [y]), q, 12) for t, d, x, y, q in CARDS], 6)

# The dbt analysis queries, read from the file so the SQL lives in one place: each as a table, plus a chart
# beside it. 1 and 4 list 100+ routes/combinations, so their charts show only the 10 slowest.
# Each query ends with ';' and has a '-- N) title' comment; {{ ref('x') }} becomes dw_dbt.x.
analysis = re.sub(r"\{\{\s*ref\('(\w+)'\)\s*\}\}", r"dw_dbt.\1",
                  open(os.environ.get("ANALYSIS_SQL", "/analyses/delivery_time_stats.sql")).read())
TITLES = {"1": "1) Tempo de entrega por rota: fábrica → local do cliente",  # file comments are English
          "2": "2) Tempo de entrega por produto",
          "3": "3) Desempenho das fábricas em 2024: tempo médio e % de entregas atrasadas (> 7 dias)",
          "4": "4) Combinações fábrica × produto × destino mais lentas (só entregas com > 7 dias)"}
TOP10 = "select {label} as {x}, avg_days from (\n{q}\n) t order by avg_days desc limit 10"
CHARTS = {  # n: (title, display, x, ys, SQL around the analysis query q)
    "1": ("As 10 rotas mais lentas", "row", "route", ["avg_days"],
          TOP10.replace("{label}", "factory || ' → ' || to_location")),
    "2": ("Tempo médio de entrega por produto", "row", "product", ["avg_days"], "{q}"),
    "3": ("Fábricas em 2024: tempo médio e % de entregas atrasadas", "bar", "factory", ["avg_days", "late_pct"], "{q}"),
    "4": ("As 10 combinações mais lentas", "row", "combination", ["avg_days"],
          TOP10.replace("{label}", "factory || ' · ' || product || ' → ' || to_location")),
}
cards = []
for q in analysis.split(";"):
    if "select" in q.lower():
        n, title = re.search(r"^-- ((\d+)\).*)$", q, re.M).group(2, 1)
        if n in CHARTS:
            t, d, x, ys, sql = CHARTS[n]
            cards += [(TITLES.get(n, title), "table", {}, q.strip(), 14),
                      (t, d, chart(d, x, ys), sql.replace("{x}", x).replace("{q}", q.strip()), 10)]
        else:
            cards.append((TITLES.get(n, title), "table", {}, q.strip(), 24))
dashboard("Análises dos tempos de entrega", cards, 8)
