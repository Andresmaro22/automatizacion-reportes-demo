"""ETL de ventas sintéticas. Ejecuta con --help."""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path

FIELDS = ("id", "fecha", "cliente", "canal", "importe")
DEMO = """id,fecha,cliente,canal,importe
V001,2026-01-05,C001,tienda,125.00
V002,2026-01-06,C002,web,49.90
V002,2026-01-06,C002,web,49.90
V003,2026-01-12,C001,web,80.10
V004,fecha-invalida,C003,web,15.00
V005,2026-02-01,C003,tienda,140.00
"""

def report(source):
    reader = csv.DictReader(source)
    if not set(FIELDS).issubset(reader.fieldnames or []):
        raise ValueError("Se requieren las columnas: " + ", ".join(FIELDS))
    stats = {"validas": 0, "duplicadas": 0, "rechazadas": 0}
    groups = defaultdict(lambda: [0, set(), Decimal("0.00")])
    seen = {}
    for row in reader:
        try:
            identifier, day_text, customer, channel, amount_text = (
                (row.get(field) or "").strip() for field in FIELDS
            )
            day = date.fromisoformat(day_text)
            amount = Decimal(amount_text)
            cents = amount.quantize(Decimal("0.01"))
            if not identifier or not customer or not channel or amount != cents or cents <= 0:
                raise ValueError
        except (ValueError, InvalidOperation):
            stats["rechazadas"] += 1
            continue
        channel = channel.casefold()
        signature = (day, customer, channel, cents)
        if identifier in seen:
            stats["duplicadas" if seen[identifier] == signature else "rechazadas"] += 1
            continue
        seen[identifier] = signature
        stats["validas"] += 1
        year, week, _ = day.isocalendar()
        periods = (("diario", day.isoformat()),
                   ("semanal", f"{year}-W{week:02}"),
                   ("mensual", f"{day.year}-{day.month:02}"))
        for kind, period in periods:
            bucket = groups[kind, period, channel]
            bucket[0] += 1
            bucket[1].add(customer)
            bucket[2] += cents
    return {"calidad": stats, "resumen": [
        {"frecuencia": kind, "periodo": period, "canal": channel,
         "transacciones": qty, "clientes_unicos": len(customers), "ventas": str(amount)}
        for (kind, period, channel), (qty, customers, amount) in sorted(groups.items())
    ]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true", help="Usa ventas ficticias integradas")
    group.add_argument("--entrada", type=Path, help="CSV con encabezado; no uses datos sensibles")
    args = parser.parse_args()
    try:
        with (StringIO(DEMO) if args.demo else args.entrada.open(encoding="utf-8-sig", newline="")) as source:
            result = report(source)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
