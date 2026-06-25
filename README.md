# 📋 Radar de Licitaciones

[![CI](https://github.com/Arriola123456/radar-licitaciones/actions/workflows/ci.yml/badge.svg)](https://github.com/Arriola123456/radar-licitaciones/actions)
<!-- Si publicas el repo con otro nombre/usuario, ajusta la URL del badge. -->

> **Encontramos al instante las licitaciones del Estado peruano que le calzan a tu empresa —con monto, fecha de cierre y link— para que no pierdas ninguna oportunidad de venta.**

**Demo en vivo:** https://radar-licitaciones-peru.streamlit.app/
**Video (2–3 min):** _(pendiente)_

Proyecto Final · *Data Science con Python 2026-I* · Universidad del Pacífico
Docente: Alexander Quispe · Founder: **Manuel Alfredo Arriola Montenegro**

---

## El problema

El Estado peruano compra miles de millones de soles al año vía SEACE, pero:
- Las convocatorias se publican **constantemente** y con **plazos cortos**.
- SEACE es un portal lento y difícil de filtrar por rubro.
- Las PYMEs proveedoras **no tienen a alguien revisándolo todo el día** → se les pasan oportunidades de venta que valen miles o cientos de miles de soles.

**Segmento:** PYMEs que venden bienes/servicios al Estado, y estudios/consultores que las asesoran.

## La solución & el insight

El proveedor describe su rubro en una frase → le mostramos las convocatorias **abiertas** que le calzan, rankeadas, con monto, **días para el cierre** y link directo a las bases. Una capa de IA expande su rubro y explica **por qué cada convocatoria le conviene**.

**Insight (por qué no lo mata ChatGPT):** esto **no es un cálculo que se pide una vez** — es **vigilancia continua + matching + gestión de plazos**. Un chatbot no monitorea SEACE por ti 24/7, no te avisa que una convocatoria cierra mañana, ni cruza tu perfil contra cientos de procesos nuevos cada semana. Nosotros sí.

## Why now?

Perú publica **todas** sus contrataciones en formato abierto estándar (**OCDS**) — data oficial, estructurada y gratuita. Eso + LLMs baratos para el matching semántico + Streamlit para desplegar en horas. Esta ventana no existía hace pocos años.

---

## Cómo correrlo localmente

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt

# (opcional) IA: copia el ejemplo y pega una API key GRATIS de Groq
copy .env.example .env

# generar el snapshot de convocatorias (una vez)
python tools/extract_convocatorias.py

streamlit run app.py
```

La app funciona **sin API key** (búsqueda por palabras clave). Con una key gratis de
Groq se activa el análisis con IA (expansión de rubro + por qué te conviene).

## Arquitectura

```
Empresa (describe su rubro)
        │
        ▼
  [ app.py · Streamlit ]  ── interfaz: tarjetas con monto, días para cierre, link
        │
        ├──► [ ai/matcher.py ]  ── LLM (formato OpenAI): expande el rubro y explica el match
        │
        ▼
  [ backend/convocatorias.py ]  ── búsqueda y ranking sobre el snapshot
        │
        ▼
  data/convocatorias.json  ◄── tools/extract_convocatorias.py (ingesta OCDS, se corre a diario)
        │
        ▼
  Contrataciones Abiertas del Perú (OCDS / SEACE) — fuente oficial
```

## Herramientas del curso usadas (y dónde)

| Herramienta | Dónde | Para qué |
|---|---|---|
| **API de LLM (formato OpenAI)** — Lect. 9/12-13 | `ai/matcher.py` | Expande el rubro a palabras clave y explica por qué cada convocatoria conviene (proveedor gratuito: Groq) |
| **Ingesta de datos / HTTP** — Lect. 2-3 | `tools/extract_convocatorias.py` | Descarga y normaliza el dataset OCDS oficial (streaming del .gz) |
| **Streamlit** — Lect. 3-7 | `app.py` | Frontend desplegado |

> El demo corre sobre un **snapshot** de datos reales (rápido y sin caídas en vivo);
> en producción `tools/extract_convocatorias.py` se ejecuta a diario.

## Modelo de negocio

Freemium B2B. Cobramos por que no se te pase ninguna venta, no por el dato (que es público).

| Plan | Precio | Para quién |
|---|---|---|
| **Gratis** | S/ 0 | 1 rubro, alertas semanales |
| **Pro** | **S/ 99/mes** | PYME proveedora: rubros ilimitados, alertas diarias, análisis con IA |
| **Empresa** | **S/ 399/mes** | Consultoras/estudios: multi-empresa, API, alertas instantáneas |

**Contribution margin ~99%:** la data es gratis (OCDS) y el costo de IA por usuario es de centavos. **Moat:** monitoreo continuo + matching + gestión de plazos + ser el flujo de trabajo del proveedor (no la aritmética).

## Estructura del repo

```
.
├── app.py                          # frontend Streamlit
├── backend/convocatorias.py        # búsqueda y ranking sobre el snapshot
├── ai/matcher.py                   # capa LLM (expansión de rubro + explicación)
├── tools/extract_convocatorias.py  # ingesta del dataset OCDS oficial
├── data/convocatorias.json         # snapshot de convocatorias reales
├── requirements.txt · .env.example · LICENSE (MIT) · README.md
```

## Licencia

MIT — ver [LICENSE](LICENSE).
