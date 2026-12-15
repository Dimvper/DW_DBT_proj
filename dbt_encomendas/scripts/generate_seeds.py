"""Generate the dbt seed CSVs (replaces SQL_fill_db.sql).

Usage (from the dbt_encomendas/ folder):
  python scripts/generate_seeds.py                   # initial state (everything valid from 2024-01-01)
  python scripts/generate_seeds.py --apply-changes   # the SQL_update_db.sql changes, valid from 2025-04-01
Same RANDOM_SEED -> same CSVs, so runs are reproducible.
"""
import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path

RANDOM_SEED = 42
N_CLIENTS = 60
N_DELIVERIES = 5000
START, END = date(2024, 1, 1), date(2025, 12, 31)
CHANGE = date(2025, 4, 1)  # day the SQL_update_db.sql changes take effect
GONE_PRODUCTS, GONE_CLIENTS = {10}, {7, 9}  # soft-deleted on CHANGE: no deliveries from that day on
OUT = Path(__file__).resolve().parent.parent / "seeds"

FACTORIES = [  # factory_id = position + 1
    ("Fábrica Norte", "Produção de componentes metálicos", "Maia"),
    ("Fábrica Litoral", "Montagem de motores e bombas", "Aveiro"),
    ("Fábrica Centro", "Produção de perfis e chapas", "Leiria"),
    ("Fábrica Sul", "Componentes elétricos", "Setúbal"),
    ("Fábrica Minho", "Fixação e pequenas peças", "Braga"),
    ("Fábrica Interior", "Armazém e logística", "Viseu"),
    ("Fábrica Douro", "Tratamento de superfícies", "Vila Real"),
    ("Fábrica Atlântico", "Produção de válvulas e tubagens", "Matosinhos"),
    ("Fábrica Planície", "Montagem de quadros elétricos", "Évora"),
    ("Fábrica Algarve", "Embalagem e expedição", "Faro"),
]

# (name, description, price, factory_ids that make it, (min_qty, max_qty), (min_days, max_days))
PRODUCTS = [
    ("Parafuso M6", "Parafuso sextavado em aço inox, 6mm", 0.15, [1, 5, 7], (200, 1500), (1, 6)),
    ("Parafuso M8", "Parafuso sextavado em aço inox, 8mm", 0.22, [1, 5, 8], (200, 1500), (1, 6)),
    ("Porca M6", "Porca em aço galvanizado, 6mm", 0.05, [5, 7, 10], (300, 2000), (1, 5)),
    ("Anilha 8mm", "Anilha lisa em aço zincado", 0.03, [5, 6, 10], (500, 3000), (1, 5)),
    ("Rolamento 6204", "Rolamento de esferas 20x47x14", 4.90, [1, 6], (20, 200), (3, 9)),
    ("Rolamento 6305", "Rolamento de esferas 25x62x17", 7.50, [1, 6], (20, 150), (3, 9)),
    ("Correia Trapezoidal", "Correia em borracha perfil A", 12.80, [3, 6], (10, 100), (4, 10)),
    ("Motor Elétrico 1kW", "Motor trifásico 1kW 1400rpm", 189.00, [2, 4], (1, 10), (7, 20)),
    ("Motor Elétrico 3kW", "Motor trifásico 3kW 1400rpm", 349.00, [2, 4], (1, 6), (10, 25)),
    ("Bomba Hidráulica", "Bomba de engrenagens 10cc", 229.90, [2, 8], (1, 5), (8, 21)),
]

FIRST = ["José", "Maria", "Pedro", "Ana", "Tiago", "Inês", "Rui", "Sofia", "Diogo", "Marta",
         "João", "Beatriz", "Miguel", "Carla", "Nuno", "Rita", "Paulo", "Joana", "André", "Catarina"]
LAST = ["Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Martins", "Sousa",
        "Gomes", "Lopes", "Rodrigues", "Fernandes", "Almeida", "Ribeiro", "Carvalho"]
CITIES = ["Porto", "Lisboa", "Braga", "Coimbra", "Aveiro", "Maia", "Faro", "Viseu",
          "Leiria", "Guimarães", "Setúbal", "Évora", "Funchal"]  # not Sintra: client 2 moves there


def nif(rng):
    """Random 9-digit Portuguese NIF with a valid check digit (first digit 1-3 = individual)."""
    digits = [rng.randint(1, 3)] + [rng.randint(0, 9) for _ in range(7)]
    check = 11 - sum(d * w for d, w in zip(digits, range(9, 1, -1))) % 11
    return "".join(map(str, digits)) + str(0 if check >= 10 else check)


def write(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}.csv: {len(rows)} rows")


def main():
    rng = random.Random(RANDOM_SEED)
    OUT.mkdir(exist_ok=True)
    first_day = START.isoformat()  # updated_at: when this version became valid (used by snapshots)

    write("raw_factories", ["factory_id", "name", "description", "location"],
          [(i, *f) for i, f in enumerate(FACTORIES, 1)])

    products = [[i, n, d, p, first_day] for i, (n, d, p, *_) in enumerate(PRODUCTS, 1)]

    names = rng.sample([f"{a} {b}" for a in FIRST for b in LAST], N_CLIENTS)  # unique names
    nifs = set()
    while len(nifs) < N_CLIENTS:  # unique NIFs
        nifs.add(nif(rng))
    clients = [[i, n, rng.choice(CITIES), v, first_day] for i, (n, v) in enumerate(zip(names, sorted(nifs)), 1)]

    if "--apply-changes" in sys.argv:  # same changes as SQL_update_db.sql
        changed = CHANGE.isoformat()
        # columns: products = id, name, description, price, updated_at | clients = id, name, address, nif, updated_at
        products[4][3], products[4][4] = 5.20, changed    # product 5 Rolamento 6204: 4.90 -> 5.20
        products[7][3], products[7][4] = 199.00, changed  # product 8 Motor 1kW: 189.00 -> 199.00
        clients[1][2], clients[1][4] = "Sintra", changed  # client 2 moves
        products = [r for r in products if r[0] not in GONE_PRODUCTS]  # removed row = soft delete
        clients = [r for r in clients if r[0] not in GONE_CLIENTS]

    write("raw_products", ["product_id", "name", "description", "price_unit", "updated_at"], products)
    write("raw_clients", ["client_id", "name", "address", "nif", "updated_at"], clients)

    span = (END - START).days
    rows = []
    for i in range(1, N_DELIVERIES + 1):
        while True:  # redraw until no deleted product/client is delivered after CHANGE
            pid, cid = rng.randint(1, len(PRODUCTS)), rng.randint(1, N_CLIENTS)
            _, _, _, factories, (qmin, qmax), (dmin, dmax) = PRODUCTS[pid - 1]
            arrival = START + timedelta(days=rng.randint(0, span - dmax))  # delivery stays <= END
            delivery = arrival + timedelta(days=rng.randint(dmin, dmax))
            if delivery < CHANGE or (pid not in GONE_PRODUCTS and cid not in GONE_CLIENTS):
                break
        rows.append((i, pid, rng.choice(factories), cid,
                     arrival.isoformat(), delivery.isoformat(), rng.randint(qmin, qmax)))
    write("raw_deliveries", ["delivery_id", "product_id", "factory_id", "client_id",
                             "arrival_date", "delivery_date", "quantity"], rows)


if __name__ == "__main__":
    main()
