"""Capa de IA: traduce una pregunta en español a una consulta del BCRP.

Usa Claude (Anthropic) con *structured outputs*: el modelo está OBLIGADO a
responder con un JSON que valida contra un esquema cuyo campo `codigo` es un
enum de los códigos de nuestro catálogo verificado. Es decir, **el modelo nunca
puede inventar un código de serie** — solo elige entre los que sabemos que
existen y traen datos reales.

El número final NO lo produce el modelo: lo trae `backend.bcrp` en vivo de la
API oficial. El modelo solo decide *qué* indicador y *qué* rango mostrar.

Requiere la variable de entorno ANTHROPIC_API_KEY.
El modelo se elige con CIFRA_MODELO (por defecto claude-haiku-4-5; puedes
ponerlo en claude-opus-4-8 para máxima capacidad).
"""
from __future__ import annotations

import datetime as dt
import json
import os

import anthropic

from backend.bcrp import CATALOGO, formato_periodo

MODELO = os.environ.get("CIFRA_MODELO", "claude-haiku-4-5")

# Esquema de salida: 'codigo' solo puede ser uno de nuestros códigos verificados.
_SCHEMA = {
    "type": "object",
    "properties": {
        "codigo": {"type": "string", "enum": list(CATALOGO.keys())},
        "anio_desde": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "anio_hasta": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "explicacion": {"type": "string"},
    },
    "required": ["codigo", "anio_desde", "anio_hasta", "explicacion"],
    "additionalProperties": False,
}


def _catalogo_texto() -> str:
    return "\n".join(
        f"- {cod}: {m['nombre']} (frecuencia {m['frecuencia']}, unidad {m['unidad']})"
        for cod, m in CATALOGO.items()
    )


def responder(pregunta: str) -> dict:
    """Devuelve {codigo, desde, hasta, explicacion} para una pregunta en español."""
    client = anthropic.Anthropic()  # lee ANTHROPIC_API_KEY del entorno
    hoy = dt.date.today()

    system = (
        "Eres el motor de Cifra: traduces preguntas en español sobre la economía "
        "peruana al indicador oficial del BCRP más adecuado. Elige SIEMPRE un "
        "código de la lista. Si el usuario menciona años concretos (p. ej. 2022, "
        "'desde 2019'), ponlos en anio_desde / anio_hasta; si no menciona fechas, "
        "deja ambos en null (se mostrarán los últimos ~2 años). En 'explicacion' "
        "escribe una frase breve en español diciendo qué indicador elegiste y por "
        f"qué. Hoy es {hoy.isoformat()}.\n\nSeries disponibles:\n{_catalogo_texto()}"
    )

    resp = client.messages.create(
        model=MODELO,
        max_tokens=512,
        system=system,
        messages=[{"role": "user", "content": pregunta}],
        output_config={"format": {"type": "json_schema", "schema": _SCHEMA}},
    )

    text = next(b.text for b in resp.content if b.type == "text")
    data = json.loads(text)

    codigo = data["codigo"]
    freq = CATALOGO[codigo]["frecuencia"]
    anio_desde = data.get("anio_desde")
    anio_hasta = data.get("anio_hasta")

    if anio_desde:
        desde = formato_periodo(dt.date(anio_desde, 1, 1), freq)
        fin = dt.date(anio_hasta, 12, 31) if (anio_hasta and anio_hasta < hoy.year) else hoy
        hasta = formato_periodo(fin, freq)
    else:
        dos_anios_atras = hoy.replace(year=hoy.year - 2)
        desde = formato_periodo(dos_anios_atras, freq)
        hasta = formato_periodo(hoy, freq)

    return {
        "codigo": codigo,
        "desde": desde,
        "hasta": hasta,
        "explicacion": data.get("explicacion", ""),
    }
