"""Cifra — estadísticas oficiales del Perú en lenguaje natural.

App Streamlit. Dos modos de uso:
  1. Pregunta en español (usa la capa de IA en ai/agent.py; requiere API key).
  2. Selector manual de indicadores (siempre funciona, sin IA).

Ejecutar localmente:  streamlit run app.py
"""
import datetime as dt
import os

import plotly.express as px
import streamlit as st

from backend.bcrp import CATALOGO, fetch_serie, formato_periodo, url_fuente

st.set_page_config(page_title="Cifra", page_icon="📊", layout="centered")

# Config de la key: en local desde .env; en Streamlit Cloud desde st.secrets.
# Volcamos ambos a variables de entorno para que ai/agent.py las lea igual.
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass
try:
    for _k, _v in st.secrets.items():
        os.environ.setdefault(_k, str(_v))
except Exception:
    pass

st.title("📊 Cifra")
st.caption(
    "Estadísticas oficiales del Perú en lenguaje natural. "
    "Datos en vivo del BCRP — **nunca inventamos cifras.**"
)


def mostrar_serie(codigo: str, desde: str, hasta: str, nota: str | None = None) -> None:
    """Descarga y renderiza una serie: métrica + gráfico + tabla + fuente."""
    try:
        df = fetch_serie(codigo, desde, hasta)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No pude obtener la serie {codigo}: {exc}")
        return
    if df.empty:
        st.warning("La fuente oficial no devolvió datos para ese rango. "
                   "(No mostramos un número inventado.)")
        return

    titulo = df.attrs.get("titulo", codigo)
    meta = CATALOGO.get(codigo, {})
    unidad = meta.get("unidad", "")

    ultimo = df.iloc[-1]
    delta = None
    if len(df) >= 2:
        delta = round(ultimo["valor"] - df.iloc[-2]["valor"], 4)

    if nota:
        st.info(nota)
    st.metric(
        label=f"{titulo} · último dato ({ultimo['periodo']})",
        value=f"{ultimo['valor']:.4g} {unidad}".strip(),
        delta=delta,
    )

    fig = px.line(df, x="fecha", y="valor", markers=True, title=titulo)
    fig.update_layout(xaxis_title="", yaxis_title=unidad, height=380)
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Ver datos y fuente"):
        st.dataframe(df[["periodo", "valor"]], use_container_width=True, hide_index=True)
        st.markdown(
            f"**Fuente:** {meta.get('fuente', 'BCRP')} · "
            f"Serie `{codigo}` — [ficha oficial]({url_fuente(codigo)})"
        )


# ---------------------------------------------------------------------------
# Modo 1: pregunta en lenguaje natural
# ---------------------------------------------------------------------------
st.subheader("Pregunta en español")
pregunta = st.text_input(
    "Ejemplo: ¿cuánto fue la inflación en el último año?",
    placeholder="Escribe tu pregunta…",
)

if pregunta:
    try:
        from ai.agent import responder  # import perezoso: si no hay key, cae al except

        with st.spinner("Pensando…"):
            res = responder(pregunta)
        mostrar_serie(
            res["codigo"],
            res.get("desde"),
            res.get("hasta"),
            nota=res.get("explicacion"),
        )
    except Exception as exc:  # noqa: BLE001
        st.warning(
            "La búsqueda en lenguaje natural aún no está configurada "
            "(falta la API key del LLM). Usa el selector de abajo mientras tanto."
        )
        st.caption(f"Detalle técnico: {exc}")

st.divider()

# ---------------------------------------------------------------------------
# Modo 2: selector manual (siempre disponible)
# ---------------------------------------------------------------------------
st.subheader("…o elige un indicador")

opciones = {f"{m['nombre']}  ·  {cod}": cod for cod, m in CATALOGO.items()}
etiqueta = st.selectbox("Indicador", list(opciones.keys()))
codigo = opciones[etiqueta]
frecuencia = CATALOGO[codigo]["frecuencia"]

col1, col2 = st.columns(2)
hoy = dt.date.today()
f_desde = col1.date_input("Desde", dt.date(2024, 1, 1))
f_hasta = col2.date_input("Hasta", hoy)

if st.button("Consultar", type="primary"):
    mostrar_serie(
        codigo,
        formato_periodo(f_desde, frecuencia),
        formato_periodo(f_hasta, frecuencia),
    )

st.divider()
st.caption(
    "Cifra · Proyecto Final — Data Science con Python 2026-I · "
    "Universidad del Pacífico. Datos: BCRP."
)
