"""Radar de Licitaciones — encuentra licitaciones del Estado peruano para tu empresa.

Ingresas qué vende/hace tu empresa → te mostramos las convocatorias abiertas que
te calzan, rankeadas, con monto, días para el cierre y link a SEACE. Una capa de
IA (opcional) expande tu rubro y explica por qué cada convocatoria te conviene.

Datos oficiales: Contrataciones Abiertas del Perú (estándar OCDS / SEACE).
Ejecutar:  streamlit run app.py
"""
import os

import streamlit as st

from backend.convocatorias import buscar, cargar, fecha_referencia, rubros_disponibles

st.set_page_config(page_title="Radar de Licitaciones", page_icon="📋", layout="wide")

# Key del LLM: en local desde .env; en Streamlit Cloud desde st.secrets.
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


def soles(monto) -> str:
    return f"S/ {monto:,.0f}" if monto else "—"


with st.sidebar:
    st.header("📋 Radar de Licitaciones")
    st.markdown(
        "**Para quién:** PYMEs que le venden al Estado y no quieren perderse ninguna "
        "licitación.\n\n"
        "**Cómo funciona:** describe tu rubro → te mostramos las convocatorias abiertas "
        "que te calzan, con monto, días para el cierre y link a las bases.\n\n"
        "**Datos:** Contrataciones Abiertas del Perú (OCDS / SEACE), oficiales."
    )
    st.caption(f"Snapshot — 'hoy' simulado: {fecha_referencia().isoformat()}")

st.title("📋 Radar de Licitaciones")
st.markdown(
    "#### El Estado peruano convocó **S/ 166 mil millones** en 2026. "
    "¿Cuánto de eso es para tu empresa?"
)

datos = cargar()
if not datos:
    st.warning("Falta el snapshot de datos. Corre:  `python tools/extract_convocatorias.py`")
    st.stop()

# Ejemplos clicables para un demo instantáneo
EJEMPLOS = [
    "construcción de obras y pistas", "servicio de limpieza", "suministro de alimentos",
    "equipos de cómputo", "seguridad y vigilancia", "mantenimiento de vehículos",
]
if "q" not in st.session_state:
    st.session_state.q = ""

st.write("Prueba con un ejemplo, o escribe tu rubro:")
chips = st.columns(len(EJEMPLOS))
for i, ej in enumerate(EJEMPLOS):
    if chips[i].button(ej, use_container_width=True):
        st.session_state.q = ej

c1, c2 = st.columns([4, 1])
perfil = c1.text_input(
    "¿Qué vende o hace tu empresa?",
    key="q",
    placeholder="Ej: construcción y mantenimiento de obras viales",
)
buscar_click = c2.button("🔍 Buscar", type="primary", use_container_width=True)

with st.expander("Filtros y orden"):
    f1, f2, f3 = st.columns(3)
    solo_abiertas = f1.checkbox("Solo abiertas (no vencidas)", value=True)
    monto_min = f2.number_input("Monto mínimo (S/)", min_value=0, value=0, step=50000)
    monto_max = f3.number_input("Monto máximo (S/, 0 = sin tope)", min_value=0, value=0, step=50000)
    orden = st.radio(
        "Ordenar por", ["Relevancia", "Cierre más próximo", "Mayor monto"], horizontal=True
    )

st.caption("💡 Rubros frecuentes: " + " · ".join(rubros_disponibles(8)))

if buscar_click or perfil:
    from ai import matcher

    ia = matcher.hay_ia()
    consulta = perfil
    if perfil and ia:
        with st.spinner("Analizando tu rubro con IA…"):
            consulta = matcher.expandir_perfil(perfil)

    resultados = buscar(
        consulta,
        monto_min=monto_min or None,
        monto_max=monto_max or None,
        solo_abiertas=solo_abiertas,
        limite=20,
    )

    if orden == "Mayor monto":
        resultados.sort(key=lambda r: -(r.get("monto") or 0))
    elif orden == "Cierre más próximo":
        resultados.sort(key=lambda r: r["dias"] if r.get("dias") is not None else 99999)

    razones: dict = {}
    if resultados and ia:
        with st.spinner("Evaluando cuáles te convienen…"):
            razones = matcher.explicar(perfil or "empresa proveedora del Estado", resultados[:10])

    total_monto = sum((r.get("monto") or 0) for r in resultados)
    m1, m2, m3 = st.columns(3)
    m1.metric("Oportunidades", len(resultados))
    m2.metric("Monto en juego", soles(total_monto))
    m3.metric("IA", "activa ✅" if ia else "palabras clave")

    if resultados:
        if st.button("🔔 Activar alerta para este rubro"):
            preview = "\n".join(
                f"- **{r['entidad']}** · {soles(r.get('monto'))} · cierra en {r.get('dias')} d"
                for r in resultados[:5]
            )
            st.info(
                "📩 **Vista previa de tu alerta** (en producción llega a tu correo / "
                f"WhatsApp a diario):\n\nEncontramos **{len(resultados)}** convocatorias "
                f"para *{perfil or 'tu rubro'}*:\n\n{preview}"
            )
    else:
        st.info("No encontré convocatorias para ese rubro. Prueba otras palabras o quita filtros.")

    for r in resultados:
        with st.container(border=True):
            a, b = st.columns([5, 1])
            a.markdown(f"### {r['entidad']}")
            dias = r.get("dias")
            if dias is None:
                b.markdown("**—**")
            elif dias < 0:
                b.markdown(f"🔴 cerró hace {abs(dias)} d")
            elif dias <= 7:
                b.markdown(f"🟠 **cierra en {dias} d**")
            else:
                b.markdown(f"🟢 cierra en {dias} d")

            st.write(r.get("descripcion", "")[:280])

            meta = [f"💰 {soles(r.get('monto'))}"]
            if r.get("metodo"):
                meta.append(f"📄 {r['metodo']}")
            if r.get("cierre"):
                meta.append(f"📅 cierre {r['cierre']}")
            st.caption("  ·  ".join(meta))

            if razones.get(r["ocid"]):
                st.success("🤖 " + razones[r["ocid"]])
            if r.get("categorias"):
                st.caption("Rubros: " + " | ".join(r["categorias"][:3]))
            if r.get("url"):
                st.markdown(f"[📎 Ver bases / documentos en SEACE]({r['url']})")
            if ia and st.button("🤖 Cómo postular", key=f"asesor_{r['ocid']}"):
                with st.spinner("Generando plan de postulación…"):
                    plan = matcher.asesor(perfil or "empresa proveedora del Estado", r)
                if plan:
                    st.markdown(plan)

st.divider()
st.caption(
    "Datos: Contrataciones Abiertas del Perú (OCDS / SEACE). "
    "Snapshot; en producción se actualiza a diario y usa la fecha real."
)
