"""Extrae un snapshot de convocatorias reales del Estado peruano (OCDS 2026).

Fuente: registro global de Open Contracting (data.open-contracting.org),
publicación de Perú (OECE/SEACE), archivo 2026 en formato JSONL comprimido.
Cada línea es un proceso de contratación compilado (estándar OCDS).

Hace streaming del .gz (no descarga todo a disco), normaliza los campos que
nos importan, se queda con convocatorias con monto > 0 y fecha de cierre, y
guarda las más recientes en data/convocatorias.json.

Uso:  python tools/extract_convocatorias.py
Script de preparación de datos (se corre una vez / a diario), no parte de la app.
"""
from __future__ import annotations

import gzip
import json
import os
import urllib.request

URL = "https://data.open-contracting.org/en/publication/135/download?name=2026.jsonl.gz"
OUT = "data/convocatorias.json"
MAX = 1500


def mejor_descripcion(tender: dict) -> str:
    items = tender.get("items") or []
    descs = [i.get("description") for i in items if i.get("description")]
    if descs:
        return max(descs, key=len).replace("¿", "").strip()
    return (tender.get("description") or tender.get("title") or "").strip()


def categorias(tender: dict) -> list[str]:
    cats = set()
    for it in tender.get("items") or []:
        c = it.get("classification") or {}
        if c.get("description"):
            cats.add(c["description"].strip()[:80])
        for ac in it.get("additionalClassifications") or []:
            if ac.get("description"):
                cats.add(ac["description"].strip()[:80])
    return sorted(cats)[:5]


def url_seace(tender: dict) -> str:
    for d in tender.get("documents") or []:
        if d.get("url"):
            return d["url"]
    return ""


def normaliza(rec: dict) -> dict:
    tender = rec.get("tender") or {}
    val = tender.get("value") or {}
    tp = tender.get("tenderPeriod") or {}
    return {
        "ocid": rec.get("ocid"),
        "titulo": (tender.get("title") or "").strip(),
        "entidad": ((rec.get("buyer") or {}).get("name") or "").strip(),
        "descripcion": mejor_descripcion(tender),
        "categorias": categorias(tender),
        "monto": val.get("amount_PEN") or val.get("amount"),
        "moneda": val.get("currency") or "PEN",
        "metodo": tender.get("procurementMethodDetails") or tender.get("procurementMethod") or "",
        "inicio": (tp.get("startDate") or "")[:10],
        "cierre": (tp.get("endDate") or "")[:10],
        "url": url_seace(tender),
        "fecha_registro": (rec.get("date") or "")[:10],
    }


def main() -> None:
    candidatos = []
    total = 0

    req = urllib.request.Request(URL, headers={"User-Agent": "cifra-extract/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        with gzip.GzipFile(fileobj=resp) as gz:
            for raw in gz:
                total += 1
                try:
                    rec = json.loads(raw)
                except Exception:
                    continue
                tender = rec.get("tender") or {}
                if not (tender.get("tenderPeriod") or {}).get("endDate"):
                    continue
                if not tender.get("title"):
                    continue
                item = normaliza(rec)
                if item["monto"] and item["monto"] > 0:
                    candidatos.append(item)
                if total % 50000 == 0:
                    print(f"... {total} leídos, {len(candidatos)} candidatos", flush=True)

    # más recientes primero, por fecha de cierre
    candidatos.sort(key=lambda r: (r.get("cierre") or ""), reverse=True)
    salida = candidatos[:MAX]

    os.makedirs("data", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)

    print("=== RESUMEN ===")
    print("total leídos:   ", total)
    print("candidatos>0:   ", len(candidatos), "-> guardados:", len(salida))
    if salida:
        n = len(salida)
        cierres = [r["cierre"] for r in salida]
        print("cierre máx:     ", cierres[0])
        print("cierre p25:     ", cierres[n // 4])
        print("cierre p50:     ", cierres[n // 2])
        print("cierre mín:     ", cierres[-1])
        montos = sorted((r["monto"] for r in salida))
        print("monto mediano:  ", f"S/ {montos[n // 2]:,.0f}")
        print("ejemplo:", json.dumps(salida[0], ensure_ascii=False)[:500])


if __name__ == "__main__":
    main()
