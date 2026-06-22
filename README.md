# 📊 Cifra

> **Hacemos que cualquier analista, periodista o asesor obtenga una estadística oficial peruana —con su fuente y su gráfico— preguntando en español, sin saber qué serie, encuesta o módulo buscar.**

**Demo en vivo:** _(pendiente — URL de Streamlit Cloud)_
**Video (2–3 min):** _(pendiente — link YouTube/Loom)_

Proyecto Final · *Data Science con Python 2026-I* · Universidad del Pacífico
Docente: Alexander Quispe · Founder: **Manuel Alfredo Arriola Montenegro**

---

## El problema

Conseguir una cifra oficial peruana (inflación, tipo de cambio, PBI, tasa de
referencia, pobreza…) debería tomar segundos. Hoy toma horas:

- La data **es pública y gratis**, pero está fragmentada en cientos de series con
  códigos crípticos (`PN01273PM`) y encuestas con módulos que solo un economista
  entrenado sabe navegar.
- Periodistas de economía, analistas junior y asesores congresales terminan
  buscando a mano en las webs del BCRP/INEI, o le piden el favor a un economista.

## La solución & el insight

Cifra traduce una pregunta en español a la consulta correcta, trae el dato **en
vivo de la fuente oficial** y lo devuelve con gráfico y cita.

**El insight (no obvio):** la fricción no es que falte data —sobra—, sino el
conocimiento experto para navegarla. Un LLM con esas "llaves" colapsa ese trabajo
a segundos. Y como el número **siempre** viene de la API oficial en tiempo real,
**el modelo nunca alucina la cifra**: solo traduce la pregunta y la redacta.

## Why now?

APIs públicas estables (BCRP) + LLMs con *tool-use* confiable + agentes de código
(Claude Code) para construir el backend en horas. Esta ventana no existía hace 3 años.

---

## Cómo correrlo localmente

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Configura tu API key (copia el ejemplo y edítalo)
copy .env.example .env          # elige un proveedor gratuito y pega tu CIFRA_API_KEY

streamlit run app.py
```

El **selector manual de indicadores funciona sin API key**. La búsqueda en
lenguaje natural requiere la key del LLM.

## Arquitectura

```
Usuario (pregunta en español)
        │
        ▼
  [ app.py · Streamlit ]  ── frontend + render (gráfico Plotly, métricas, tabla)
        │
        ▼
  [ ai/agent.py ]  ── API de LLM (formato OpenAI; proveedor gratuito): pregunta → código de serie + rango
        │
        ▼
  [ backend/bcrp.py ]  ── cliente HTTP a la API oficial del BCRP
        │
        ▼
  API estadísticas BCRP  ── fuente de la verdad (datos en vivo, nunca inventados)
```

## Herramientas del curso usadas (y dónde)

| Herramienta del curso | Dónde en el repo | Para qué |
|---|---|---|
| **API de LLM (formato OpenAI)** — Lect. 9/12-13 | `ai/agent.py` | Traduce la pregunta en español al código de serie y rango de fechas (proveedor gratuito: Groq / Gemini / DeepSeek vía SDK de OpenAI) |
| **Web scraping** (`requests`/`BeautifulSoup`) — Lect. 2–3 | `backend/` | Ingesta de indicadores complementarios no expuestos por API |
| **Streamlit** — Lect. 3–7 | `app.py` | Frontend desplegado |

> Parte del código fue generada/asistida con **Claude Code** como co-founder
> técnico, y revisada y entendida línea por línea por el founder.

## Estructura del repo

```
cifra/
├── app.py                 # frontend Streamlit
├── backend/
│   └── bcrp.py            # cliente de la API del BCRP + catálogo verificado
├── ai/
│   └── agent.py           # capa LLM (tool-use)  [en construcción]
├── docs/                  # pitch deck, capturas, diagrama, video
│   └── research/          # evidencia de validación (entrevistas)
├── requirements.txt
├── .env.example
├── LICENSE                # MIT
└── README.md
```

## Licencia

MIT — ver [LICENSE](LICENSE).
