"""Estadísticas de mercado REALES del archivo OCDS 2026 (insumo para el pitch).

Hace streaming del dataset oficial y calcula el tamaño del mercado de compras
del Estado en 2026, conteos por rubro/entidad/método/mes. Cifras reales, no
inventadas — para las secciones de Mercado y Validación del pitch.

Uso:  python tools/stats_mercado.py
"""
from __future__ import annotations

import gzip
import json
import urllib.request
from collections import Counter

URL = "https://data.open-contracting.org/en/publication/135/download?name=2026.jsonl.gz"


def main() -> None:
    total = con_monto = 0
    suma = 0.0
    por_mes: Counter = Counter()
    rubros: Counter = Counter()
    entidades: Counter = Counter()
    metodos: Counter = Counter()

    req = urllib.request.Request(URL, headers={"User-Agent": "cifra-stats/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        with gzip.GzipFile(fileobj=resp) as gz:
            for raw in gz:
                total += 1
                try:
                    rec = json.loads(raw)
                except Exception:
                    continue
                t = rec.get("tender") or {}
                v = t.get("value") or {}
                m = v.get("amount_PEN") or v.get("amount") or 0
                if m and m > 0:
                    con_monto += 1
                    suma += m
                mes = (rec.get("date") or "")[:7]
                if mes:
                    por_mes[mes] += 1
                ent = (rec.get("buyer") or {}).get("name")
                if ent:
                    entidades[ent] += 1
                for it in t.get("items") or []:
                    c = (it.get("classification") or {}).get("description")
                    if c:
                        rubros[c.strip()[:60]] += 1
                md = t.get("procurementMethodDetails")
                if md:
                    metodos[md] += 1
                if total % 50000 == 0:
                    print("...", total, flush=True)

    print("=== MERCADO 2026 (real, OCDS Perú) ===")
    print("convocatorias totales:", total)
    print("con monto > 0:        ", con_monto)
    print(f"monto total convocado: S/ {suma:,.0f}")
    print("por mes:", dict(sorted(por_mes.items())))
    print("\ntop 12 rubros:")
    for r, c in rubros.most_common(12):
        print(f"  {c:6d}  {r}")
    print("\ntop 10 entidades:")
    for e, c in entidades.most_common(10):
        print(f"  {c:6d}  {e}")
    print("\nmétodos:")
    for md, c in metodos.most_common(10):
        print(f"  {c:6d}  {md}")


if __name__ == "__main__":
    main()
