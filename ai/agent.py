"""Capa de IA: traduce una pregunta en español a una consulta del BCRP.

Usa el **SDK de OpenAI** apuntado a un proveedor compatible. Como casi todos
los LLMs gratuitos hablan el formato OpenAI, basta cambiar 3 variables de
entorno para usar Groq, Google Gemini, DeepSeek u OpenRouter — sin tocar código.

Presets (base_url / modelo):
  Groq       https://api.groq.com/openai/v1                       llama-3.3-70b-versatile
  Gemini     https://generativelanguage.googleapis.com/v1beta/openai  gemini-2.5-flash
  DeepSeek   https://api.deepseek.com/v1                           deepseek-chat
  OpenRouter https://openrouter.ai/api/v1                          deepseek/deepseek-chat-v3:free

Diseño anti-error:
  - El modelo SOLO puede elegir un código de nuestro catálogo verificado; si
    devuelve cualquier otra cosa, caemos a un emparejamiento por palabras clave.
  - Si no hay API key o el proveedor falla, también caemos a palabras clave,
    así la búsqueda en lenguaje natural NUNCA se rompe en vivo.
  - El número final lo trae backend.bcrp de la API oficial; el LLM nunca lo inventa.
"""
from __future__ import annotations

import datetime as dt
import json
import os

from openai import OpenAI

from backend.bcrp import CATALOGO, formato_periodo

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODELO = "llama-3.3-70b-versatile"


def _cfg() -> tuple[str, str, str | None]:
    """Lee la configuración del entorno EN TIEMPO DE EJECUCIÓN.

    Así funciona igual con un .env local o con los secrets de Streamlit Cloud
    (que app.py vuelca a variables de entorno al arrancar).
    """
    return (
        os.environ.get("CIFRA_BASE_URL", DEFAULT_BASE_URL),
        os.environ.get("CIFRA_MODELO", DEFAULT_MODELO),
        os.environ.get("CIFRA_API_KEY") or os.environ.get("OPENAI_API_KEY"),
    )

# Palabras clave -> código (respaldo y validación). Orden = prioridad.
_KEYWORDS: list[tuple[tuple[str, ...], str]] = [
    (("tasa de referencia", "tasa de interes", "tasa de interés", "politica monetaria",
      "política monetaria"), "PD04722MM"),
    (("tipo de cambio", "dolar", "dólar", "dolares", "dólares", " tc ", "cambio del sol"), "PD04640PD"),
    (("pbi", "pib", "producto bruto", "crecimiento", "creció", "crecio", "actividad economica",
      "actividad económica"), "PN01728AM"),
    (("indice de precios", "índice de precios", "ipc"), "PN38705PM"),
    (("inflacion", "inflación", "precios", "costo de vida", "canasta"), "PN01273PM"),
]


def _match_keyword(pregunta: str) -> str:
    p = f" {pregunta.lower()} "
    for claves, codigo in _KEYWORDS:
        if any(c in p for c in claves):
            return codigo
    return "PN01273PM"  # por defecto: inflación (la consulta más común)


def _catalogo_texto() -> str:
    return "\n".join(
        f"- {cod}: {m['nombre']} (frecuencia {m['frecuencia']}, unidad {m['unidad']})"
        for cod, m in CATALOGO.items()
    )


def _extraer_json(texto: str) -> str:
    i, j = texto.find("{"), texto.rfind("}")
    return texto[i : j + 1] if i != -1 and j != -1 else texto


def _consultar_llm(pregunta: str) -> dict:
    base_url, modelo, api_key = _cfg()
    client = OpenAI(base_url=base_url, api_key=api_key)
    hoy = dt.date.today()
    system = (
        "Eres el motor de Cifra. Traduce la pregunta del usuario al indicador "
        "oficial del BCRP más adecuado y responde SOLO con un objeto JSON válido, "
        "sin texto adicional, con estas claves:\n"
        '  "codigo": uno EXACTO de la lista de abajo,\n'
        '  "anio_desde": entero o null (año inicial si el usuario lo menciona),\n'
        '  "anio_hasta": entero o null,\n'
        '  "explicacion": una frase breve en español de qué elegiste y por qué.\n'
        f"Si no se mencionan años, usa null en ambos. Hoy es {hoy.isoformat()}.\n\n"
        f"Indicadores disponibles:\n{_catalogo_texto()}"
    )
    kwargs = dict(
        model=modelo,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": pregunta}],
        max_tokens=400,
        temperature=0,
    )
    try:
        resp = client.chat.completions.create(response_format={"type": "json_object"}, **kwargs)
    except Exception:  # algún proveedor/modelo no soporta response_format
        resp = client.chat.completions.create(**kwargs)
    return json.loads(_extraer_json(resp.choices[0].message.content))


def responder(pregunta: str) -> dict:
    """Devuelve {codigo, desde, hasta, explicacion} para una pregunta en español."""
    hoy = dt.date.today()
    anio_desde = anio_hasta = None
    try:
        if not _cfg()[2]:
            raise RuntimeError("sin API key configurada")
        data = _consultar_llm(pregunta)
        codigo = data["codigo"]
        if codigo not in CATALOGO:
            raise ValueError(f"código fuera de catálogo: {codigo}")
        explicacion = data.get("explicacion", "")
        anio_desde, anio_hasta = data.get("anio_desde"), data.get("anio_hasta")
    except Exception:
        codigo = _match_keyword(pregunta)
        explicacion = (
            f"{CATALOGO[codigo]['nombre']} (coincidencia por palabras clave; "
            "configura una API key gratuita para respuestas más precisas)."
        )

    freq = CATALOGO[codigo]["frecuencia"]
    if anio_desde:
        desde = formato_periodo(dt.date(anio_desde, 1, 1), freq)
        fin = dt.date(anio_hasta, 12, 31) if (anio_hasta and anio_hasta < hoy.year) else hoy
        hasta = formato_periodo(fin, freq)
    else:
        desde = formato_periodo(hoy.replace(year=hoy.year - 2), freq)
        hasta = formato_periodo(hoy, freq)

    return {"codigo": codigo, "desde": desde, "hasta": hasta, "explicacion": explicacion}
