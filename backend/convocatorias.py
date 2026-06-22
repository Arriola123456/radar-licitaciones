"""Acceso y búsqueda sobre el snapshot de convocatorias del Estado (OCDS / SEACE).

Los datos son reales, extraídos del portal de Contrataciones Abiertas del Perú
(estándar OCDS) — ver tools/extract_convocatorias.py. La app lee este snapshot
local: el demo es rápido y no depende de la API en vivo durante la sustentación.
En producción, tools/extract_convocatorias.py se corre a diario para refrescar.

Cada convocatoria tiene: ocid, titulo, entidad, descripcion, categorias[],
monto, moneda, metodo, estado, inicio, cierre (YYYY-MM-DD), url, fecha_registro.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data" / "convocatorias.json"

# Palabras vacías que no aportan al match.
_STOP = {
    "de", "la", "el", "los", "las", "del", "y", "o", "en", "para", "por", "con",
    "un", "una", "al", "a", "que", "se", "su", "es", "the", "of",
}


def _norm(texto: str) -> str:
    """Minúsculas, sin tildes — para comparar de forma robusta."""
    t = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return t.lower()


@lru_cache(maxsize=1)
def cargar() -> list[dict]:
    """Carga el snapshot de convocatorias (cacheado)."""
    if not _DATA.exists():
        return []
    with open(_DATA, encoding="utf-8") as f:
        data = json.load(f)
    # texto buscable precomputado por convocatoria
    for c in data:
        campos = [c.get("titulo", ""), c.get("descripcion", ""),
                  c.get("entidad", ""), " ".join(c.get("categorias") or [])]
        c["_buscable"] = _norm(" ".join(campos))
    return data


@lru_cache(maxsize=1)
def fecha_referencia(margen_dias: int = 21) -> dt.date:
    """'Hoy' del snapshot: la fecha de cierre más reciente menos un margen, para
    que haya convocatorias 'abiertas' con horizonte variado en el demo.
    En producción (datos en vivo) se usaría dt.date.today()."""
    cierres = [c.get("cierre") for c in cargar() if c.get("cierre")]
    if not cierres:
        return dt.date.today()
    try:
        maxf = max(dt.date.fromisoformat(c) for c in cierres)
    except ValueError:
        return dt.date.today()
    return maxf - dt.timedelta(days=margen_dias)


def dias_para_cierre(cierre: str, hoy: dt.date | None = None) -> int | None:
    """Días desde hoy hasta la fecha de cierre (negativo si ya cerró)."""
    if not cierre:
        return None
    hoy = hoy or fecha_referencia()
    try:
        f = dt.date.fromisoformat(cierre)
    except ValueError:
        return None
    return (f - hoy).days


def _tokens(consulta: str) -> list[str]:
    palabras = re.findall(r"[a-zA-Záéíóúñ0-9]+", _norm(consulta))
    return [p for p in palabras if p not in _STOP and len(p) > 2]


def buscar(
    consulta: str = "",
    monto_min: float | None = None,
    monto_max: float | None = None,
    solo_abiertas: bool = True,
    limite: int = 30,
    hoy: dt.date | None = None,
) -> list[dict]:
    """Filtra y rankea convocatorias según palabras clave del rubro + monto.

    Devuelve copias enriquecidas con 'score' y 'dias' (para el cierre).
    """
    hoy = hoy or fecha_referencia()
    tokens = _tokens(consulta)
    resultados = []

    for c in cargar():
        dias = dias_para_cierre(c.get("cierre", ""), hoy)
        if solo_abiertas and dias is not None and dias < 0:
            continue
        monto = c.get("monto") or 0
        if monto_min is not None and monto < monto_min:
            continue
        if monto_max is not None and monto > monto_max:
            continue

        # score: cuántos tokens del rubro aparecen en el texto buscable
        if tokens:
            score = sum(1 for t in tokens if t in c["_buscable"])
            if score == 0:
                continue
        else:
            score = 0  # sin consulta: mostramos todas (las más próximas a cerrar)

        item = {k: v for k, v in c.items() if not k.startswith("_")}
        item["score"] = score
        item["dias"] = dias
        resultados.append(item)

    # ordena: primero por relevancia, luego por cierre más próximo
    resultados.sort(
        key=lambda r: (-r["score"], r["dias"] if r["dias"] is not None else 9999)
    )
    return resultados[:limite]


def rubros_disponibles(top: int = 25) -> list[str]:
    """Categorías más frecuentes en el snapshot (para sugerencias en la UI)."""
    from collections import Counter

    cont: Counter = Counter()
    for c in cargar():
        for cat in c.get("categorias") or []:
            cont[cat] += 1
    return [cat for cat, _ in cont.most_common(top)]


if __name__ == "__main__":  # prueba rápida
    data = cargar()
    print(f"convocatorias cargadas: {len(data)}")
    if data:
        r = buscar("construcción de obras y supervisión", limite=5, solo_abiertas=False)
        print(f"resultados para 'construcción/supervisión': {len(r)}")
        for x in r[:5]:
            print(f"  [{x['score']}] {x['monto']} {x['moneda']} | cierre {x['cierre']} | {x['titulo'][:40]}")
