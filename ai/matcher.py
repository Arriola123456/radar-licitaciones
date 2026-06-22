"""Capa de IA del Radar de Licitaciones (opcional, formato OpenAI).

Dos funciones, ambas con respaldo si no hay API key (la app funciona igual):
  - expandir_perfil: convierte la descripción de la empresa en palabras clave de
    rubro para mejorar la búsqueda (recall).
  - explicar: para las convocatorias candidatas, dice en una frase por qué le
    convienen a la empresa (precision + valor para el usuario).

Proveedor configurable por entorno (Groq / Gemini / DeepSeek / OpenRouter):
  CIFRA_API_KEY, CIFRA_BASE_URL, CIFRA_MODELO.
"""
from __future__ import annotations

import json
import os

from openai import OpenAI

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODELO = "llama-3.3-70b-versatile"


def _cfg() -> tuple[str, str, str | None]:
    return (
        os.environ.get("CIFRA_BASE_URL", DEFAULT_BASE_URL),
        os.environ.get("CIFRA_MODELO", DEFAULT_MODELO),
        os.environ.get("CIFRA_API_KEY") or os.environ.get("OPENAI_API_KEY"),
    )


def hay_ia() -> bool:
    return bool(_cfg()[2])


def _extraer_json(t: str) -> str:
    i, j = t.find("{"), t.rfind("}")
    return t[i : j + 1] if i != -1 and j != -1 else t


def expandir_perfil(texto: str) -> str:
    """Agrega palabras clave de rubro a la descripción (mejor recall). Fallback: el texto."""
    base, modelo, key = _cfg()
    if not key or not texto:
        return texto
    try:
        client = OpenAI(base_url=base, api_key=key)
        r = client.chat.completions.create(
            model=modelo,
            max_tokens=120,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Eres experto en compras públicas del Perú (SEACE). Dada la descripción "
                        "de una empresa, devuelve SOLO una lista separada por comas de 6 a 10 "
                        "palabras clave de rubro (bienes o servicios que vende) útiles para buscar "
                        "convocatorias. Sin numeración ni explicaciones."
                    ),
                },
                {"role": "user", "content": texto},
            ],
        )
        return texto + " " + (r.choices[0].message.content or "")
    except Exception:
        return texto


def explicar(perfil: str, items: list[dict]) -> dict[str, str]:
    """Devuelve {ocid: razón} de por qué cada convocatoria le conviene. {} si no hay IA."""
    base, modelo, key = _cfg()
    if not key or not items:
        return {}
    lista = [
        {
            "ocid": i.get("ocid"),
            "titulo": (i.get("titulo") or "")[:80],
            "descripcion": (i.get("descripcion") or "")[:200],
            "categorias": (i.get("categorias") or [])[:3],
        }
        for i in items
    ]
    system = (
        "Eres asesor de licitaciones del Estado peruano. Te doy la descripción de una "
        "empresa y una lista de convocatorias. Para cada una, escribe en UNA frase corta "
        "por qué le conviene a la empresa (o por qué no le calza). Responde SOLO JSON: "
        '{"razones": [{"ocid": "...", "razon": "..."}]}.'
    )
    user = f"EMPRESA: {perfil}\n\nCONVOCATORIAS:\n{json.dumps(lista, ensure_ascii=False)}"
    try:
        try:
            r = client_create(base, key, modelo, system, user, json_mode=True)
        except Exception:
            r = client_create(base, key, modelo, system, user, json_mode=False)
        data = json.loads(_extraer_json(r))
        return {x["ocid"]: x.get("razon", "") for x in data.get("razones", []) if x.get("ocid")}
    except Exception:
        return {}


def client_create(base: str, key: str, modelo: str, system: str, user: str, json_mode: bool) -> str:
    client = OpenAI(base_url=base, api_key=key)
    kwargs = dict(
        model=modelo,
        max_tokens=800,
        temperature=0,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    return client.chat.completions.create(**kwargs).choices[0].message.content or ""


def asesor(perfil: str, conv: dict) -> str:
    """Plan breve de postulación para UNA convocatoria (markdown). '' si no hay IA."""
    base, modelo, key = _cfg()
    if not key:
        return ""
    system = (
        "Eres asesor experto en compras del Estado peruano (SEACE). Dada una empresa y una "
        "convocatoria, responde en markdown breve y accionable (máx ~170 palabras), en español:\n"
        "1) **Por qué te conviene** (1-2 líneas).\n"
        "2) **Pasos para postular** (lista corta).\n"
        "3) **Documentos que suelen pedirse** en este tipo de proceso (orientativo; aclara que "
        "deben confirmarse en las bases oficiales).\n"
        "No inventes datos específicos de esta convocatoria que no aparezcan abajo."
    )
    user = (
        f"EMPRESA: {perfil}\n\nCONVOCATORIA:\n"
        f"Entidad: {conv.get('entidad')}\nObjeto: {conv.get('descripcion')}\n"
        f"Monto: S/ {conv.get('monto')}\nMétodo: {conv.get('metodo')}\n"
        f"Rubros: {', '.join(conv.get('categorias') or [])}\nCierre: {conv.get('cierre')}"
    )
    try:
        client = OpenAI(base_url=base, api_key=key)
        r = client.chat.completions.create(
            model=modelo,
            max_tokens=500,
            temperature=0.2,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return r.choices[0].message.content or ""
    except Exception:
        return ""
