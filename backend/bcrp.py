"""Cliente para la API pública de estadísticas del BCRP.

La API REST del BCRP devuelve JSON con esta forma:

    {
      "config": {"title": ..., "series": [{"name": ..., "dec": ...}]},
      "periods": [{"name": "May.2026", "values": ["3.90"]}, ...]
    }

Doc oficial: https://estadisticas.bcrp.gob.pe/estadisticas/series/ayuda/api

Principio de diseño (clave para el pitch): **nunca inventamos cifras**.
Todo número que muestra la app sale de esta llamada en vivo a la fuente
oficial. Si el código es inválido o la serie no tiene datos, devolvemos
vacío; jamás un valor "verosímil" fabricado.
"""
from __future__ import annotations

import datetime as dt

import pandas as pd
import requests

BASE = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api"

# Catálogo curado y VERIFICADO contra la API en vivo (junio 2026).
# Cada código fue probado: devuelve título y valores recientes reales.
CATALOGO: dict[str, dict] = {
    "PN01273PM": {"nombre": "Inflación — IPC Lima (var % 12 meses)", "unidad": "%",          "frecuencia": "mensual", "fuente": "BCRP"},
    "PN38705PM": {"nombre": "IPC Lima (índice, Dic.2021 = 100)",      "unidad": "índice",     "frecuencia": "mensual", "fuente": "BCRP"},
    "PD04722MM": {"nombre": "Tasa de referencia de política monetaria","unidad": "%",          "frecuencia": "mensual", "fuente": "BCRP"},
    "PN01728AM": {"nombre": "PBI (var % interanual)",                  "unidad": "%",          "frecuencia": "mensual", "fuente": "BCRP"},
    "PD04640PD": {"nombre": "Tipo de cambio venta (SBS)",             "unidad": "S/ por US$", "frecuencia": "diaria",  "fuente": "BCRP/SBS"},
    "PN01207PM": {"nombre": "Tipo de cambio promedio del periodo",     "unidad": "S/ por US$", "frecuencia": "mensual", "fuente": "BCRP"},
}

_MESES = {
    "Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Ago": 8, "Set": 9, "Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12,
}


def formato_periodo(fecha: dt.date, frecuencia: str) -> str:
    """Convierte una fecha al formato que espera la API según la frecuencia."""
    if frecuencia == "diaria":
        return fecha.strftime("%Y-%m-%d")
    if frecuencia == "anual":
        return fecha.strftime("%Y")
    return fecha.strftime("%Y-%m")  # mensual / trimestral


def _parse_periodo(nombre: str) -> pd.Timestamp | None:
    """'May.2026' -> 2026-05-01; '03.Ene.24' -> 2024-01-03; '2024' -> 2024-01-01."""
    partes = nombre.split(".")
    try:
        if len(partes) == 1:                      # anual: '2024'
            return pd.Timestamp(int(partes[0]), 1, 1)
        if len(partes) == 2:                      # mensual: 'May.2026'
            mes = _MESES.get(partes[0][:3])
            return pd.Timestamp(int(partes[1]), mes, 1) if mes else None
        if len(partes) == 3:                      # diaria: '03.Ene.24'
            dia = int(partes[0])
            mes = _MESES.get(partes[1][:3])
            anio = int(partes[2])
            anio += 2000 if anio < 100 else 0
            return pd.Timestamp(anio, mes, dia) if mes else None
    except (ValueError, TypeError):
        return None
    return None


def fetch_serie(
    codigo: str,
    desde: str | None = None,
    hasta: str | None = None,
    idioma: str = "esp",
    timeout: int = 20,
) -> pd.DataFrame:
    """Descarga una serie del BCRP y la devuelve como DataFrame ordenado.

    Columnas: fecha (Timestamp), periodo (etiqueta original), valor (float).
    El título oficial queda en ``df.attrs['titulo']``.
    Lanza ``requests.HTTPError`` si la API responde con error.
    """
    url = f"{BASE}/{codigo}/json"
    if desde and hasta:
        url += f"/{desde}/{hasta}"
    url += f"/{idioma}"

    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    titulo = data.get("config", {}).get("title", codigo)
    series = data.get("config", {}).get("series", [{}])
    nombre_serie = series[0].get("name", titulo) if series else titulo

    filas = []
    for p in data.get("periods", []):
        bruto = (p.get("values") or ["n.d."])[0]
        try:
            valor = float(bruto)
        except (ValueError, TypeError):
            valor = float("nan")  # 'n.d.' = no disponible
        filas.append({"fecha": _parse_periodo(p["name"]), "periodo": p["name"], "valor": valor})

    df = pd.DataFrame(filas).dropna(subset=["valor"])
    if "fecha" in df and df["fecha"].notna().any():
        df = df.sort_values("fecha").reset_index(drop=True)
    df.attrs["titulo"] = titulo
    df.attrs["nombre_serie"] = nombre_serie
    df.attrs["codigo"] = codigo
    return df


def url_fuente(codigo: str) -> str:
    """Link a la ficha oficial de la serie en el portal del BCRP (para citar)."""
    return f"https://estadisticas.bcrp.gob.pe/estadisticas/series/consulta/{codigo}"


if __name__ == "__main__":  # prueba rápida: python -m backend.bcrp
    for cod, meta in CATALOGO.items():
        freq = meta["frecuencia"]
        desde = formato_periodo(dt.date(2025, 1, 1), freq)
        hasta = formato_periodo(dt.date(2026, 6, 21), freq)
        df = fetch_serie(cod, desde, hasta)
        ult = df.iloc[-1] if len(df) else None
        print(f"{cod}: {meta['nombre'][:42]:42s} -> "
              f"{ult['periodo'] if ult is not None else 's/d'} = "
              f"{round(ult['valor'], 3) if ult is not None else 's/d'}")
