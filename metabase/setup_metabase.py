"""One-shot: create the Metabase admin and connect the warehouse. Safe to re-run."""
import json, os, time, urllib.error, urllib.request

B = os.environ.get("MB_URL", "http://metabase:3000") + "/api"
EMAIL, PWD = os.environ["MB_ADMIN_EMAIL"], os.environ["MB_ADMIN_PASSWORD"]
WAREHOUSE = {"engine": "postgres", "name": "ENCOMENDAS (dbt)", "is_full_sync": True,
             "details": {"host": "postgres", "port": 5432, "dbname": os.environ["POSTGRES_DB"],
                         "user": "metabase_ro", "password": os.environ["MB_RO_PASSWORD"],  # read-only role
                         "ssl": False, "schema-filters-type": "inclusion", "schema-filters-patterns": "dw_dbt"}}


def call(method, path, body=None, sid=None):
    req = urllib.request.Request(B + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", **({"X-Metabase-Session": sid} if sid else {})})
    return json.load(urllib.request.urlopen(req))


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
                                  "prefs": {"site_name": "Encomendas DW", "site_locale": "en", "allow_tracking": False}})["id"]
    print("admin created:", EMAIL)
else:
    sid = call("POST", "/session", {"username": EMAIL, "password": PWD})["id"]

if not any(d["name"] == WAREHOUSE["name"] for d in call("GET", "/database", sid=sid)["data"]):
    print("warehouse connected, id", call("POST", "/database", WAREHOUSE, sid=sid)["id"])
else:
    print("warehouse already connected")
