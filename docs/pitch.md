# Radar de Licitaciones — Pitch

*Proyecto Final · Data Science con Python 2026-I · Universidad del Pacífico*
*Formato Y Combinator. Cada sección ≈ una diapositiva.*

> Cómo usar este documento: es el guión del pitch (7 min) y la base del deck.
> Lo marcado con _(completar)_ es lo único que depende de ti (tu bio, tu foto,
> y las notas de tus 5 entrevistas). Todo lo demás está listo y con datos reales.

---

## 1. One-liner

**Radar de Licitaciones encuentra al instante las licitaciones del Estado peruano que le calzan a tu empresa —con monto, fecha de cierre y link— para que no pierdas ninguna oportunidad de venta.**

---

## 2. Founder

- **Manuel Alfredo Arriola Montenegro** — _(foto + 1 línea de bio: economista UP, experiencia en datos/econometría, etc. — completar)_.
- **Founder–market fit:** _(¿por qué tú? ej.: manejas datos públicos peruanos, conoces el dolor de navegar portales del Estado — completar)_.
- **Solo founder con IA como equipo:** Claude Code/Codex como CTO (backend + ingesta de datos), un LLM (Groq) como motor de matching, y agentes para automatizar el outreach a clientes.

---

## 3. Problema

**Quién lo sufre:** PYMEs que venden bienes y servicios al Estado (proveedores inscritos en el RNP), y los consultores/estudios que las asesoran.

**Qué tan doloroso es:**
- El Estado peruano convocó **S/ 166 mil millones** en compras solo en el **primer semestre de 2026** (≈ US$ 44 mil millones), repartidos en **83.634 convocatorias** *(dato real, fuente OCDS/SEACE — ver `tools/stats_mercado.py`)*.
- Las convocatorias se publican **constantemente** (más de **26.000 solo en mayo 2026**) y con **plazos cortos**.
- SEACE es lento y difícil de filtrar por rubro. Una PYME pequeña **no tiene a alguien revisándolo a diario** → se le pasan ventas que valen decenas o cientos de miles de soles.

**Cómo lo resuelven hoy sin nosotros:** revisando SEACE a mano (cuando se acuerdan), pagando a alguien que lo monitoree, o simplemente **perdiéndose** las convocatorias.

**Evidencia:** _(pegar 3-5 hallazgos de tus entrevistas — ver `docs/research/`. Ej.: "El proveedor X revisa SEACE 2 veces por semana y reconoce que se le pasan convocatorias")._

---

## 4. Solución & Insight

El proveedor describe su rubro en una frase → le mostramos las convocatorias **abiertas** que le calzan, rankeadas, con **monto**, **días para el cierre** y **link directo a las bases**. Una capa de IA expande su rubro y explica **por qué cada convocatoria le conviene**.

**Insight (no obvio):** el problema no es que la data no exista —es pública y gratis (OCDS)— sino que **nadie la convierte en una alerta accionable y filtrada a tu rubro, a tiempo**. El valor no es el dato; es **que no se te pase la venta**.

---

## 5. Why now?

- Perú publica **todas** sus contrataciones en el estándar abierto **OCDS** — data oficial, estructurada y gratuita (no existía hace pocos años).
- **LLMs baratos/gratuitos** (Groq) hacen el *matching* semántico rubro↔convocatoria a centavos.
- **Claude Code** permite construir y desplegar el producto en días, no meses.

---

## 6. Mercado

| | Definición | Tamaño (dato real, OCDS 2026) |
|---|---|---|
| **TAM** | Compras del Estado peruano | **S/ 166 mil millones** convocados en H1-2026, en **83.634 convocatorias** |
| **SAM** | Empresas que ya participan en licitaciones (proveedores activos) | **130.080 empresas** participaron y **41.572 ganaron** ≥1 licitación en 2026 |
| **SOM (12 meses)** | Lo que captamos el primer año | _meta:_ 300–800 cuentas **Pro** + 10–30 **Empresa** |

Fuentes: dataset OCDS de Contrataciones Abiertas del Perú (cálculo propio reproducible en `tools/stats_mercado.py`); Registro Nacional de Proveedores (RNP/OECE).

---

## 7. Competencia y moat

| Alternativa | Limitación |
|---|---|
| **Revisar SEACE a mano** ("do nothing") | Lento, se olvidan, se pierden convocatorias |
| **Contratar a alguien que monitoree** | Caro para una PYME; no escala |
| **Servicios de alertas existentes** (hay varios pagados en Perú) | Validan que el mercado paga; nos diferenciamos por **matching con IA**, UX simple y precio |
| **Preguntarle a ChatGPT** | No monitorea SEACE 24/7, no te avisa, no cruza tu perfil con cientos de procesos nuevos |

**Moat:** monitoreo **continuo** + **matching con IA** + **gestión de plazos** + ser el **flujo de trabajo** del proveedor (alertas, historial, recordatorios). No competimos en aritmética; competimos en *que no se te pase ninguna venta*.

---

## 8. Producto — demo y arquitectura

- **Demo en vivo:** _(URL de Streamlit Cloud — completar tras el deploy)_.
- **Capturas:** _(3-6 capturas del flujo en `docs/` — completar)_.
- **Arquitectura:**

```
Empresa (describe su rubro)
   → app.py (Streamlit)
   → ai/matcher.py  (LLM formato OpenAI / Groq: expande rubro + explica match)
   → backend/convocatorias.py (búsqueda + ranking)
   → data/convocatorias.json  ← tools/extract_convocatorias.py (ingesta OCDS, diaria)
   → Contrataciones Abiertas del Perú (OCDS / SEACE) — fuente oficial
```

- **Modelos/APIs de IA:** LLM **Llama 3.3 70B vía Groq** (formato OpenAI), elegido por ser **gratis, rápido** y suficiente para clasificar rubros y explicar relevancia. No alucina cifras: montos y fechas vienen del dato oficial; el LLM solo interpreta el rubro.
- **Repo:** `github.com/Arriola123456/...` — estructura limpia, README, **CI (lint+tests)**, sin secretos.

---

## 9. Modelo de negocio y pricing

| Plan | Precio | Para quién |
|---|---|---|
| **Gratis** | S/ 0 | 1 rubro, alertas semanales (captación) |
| **Pro** | **S/ 99/mes** | PYME proveedora: rubros ilimitados, alertas diarias, análisis con IA |
| **Empresa** | **S/ 399/mes** | Consultoras/estudios: multi-empresa, API, alertas instantáneas |

**Contribution margin ≈ 99%:** la data es gratis (OCDS) y el costo de IA por usuario es de **centavos** (Groq gratis / modelos baratos). Costos variables casi nulos; el costo es adquisición.

---

## 10. Go-to-market

1. **Primeros 10:** outreach directo a proveedores del RNP y a contactos en gremios (CCL, sociedades de PYMEs), + tu red UP.
2. **Primeros 100:** contenido ("las 5 licitaciones que te perdiste esta semana"), grupos de WhatsApp/LinkedIn de proveedores del Estado, alianzas con estudios contables.
3. **Primeros 1.000:** referidos (un proveedor le cuenta a otro), partnership con gremios sectoriales, freemium viral.

---

## 11. Tracción / señales tempranas

- **Mercado validado con datos reales:** 83.634 convocatorias y S/ 166 mil M en H1-2026 (no es opinión, es el dataset oficial).
- **Existen competidores pagados** → la disposición a pagar está probada.
- _(Agregar: # de entrevistas hechas, waitlist, cartas de intención, o "N proveedores probaron el demo y dieron feedback" — completar con `docs/research/`)._

---

## 12. Roadmap

- **3 meses:** alertas reales por email/WhatsApp; cubrir todas las modalidades de SEACE; filtros por región/monto/método.
- **6 meses:** checklist de requisitos por convocatoria (IA lee las bases); historial y multi-usuario; primeras cuentas Empresa.
- **12 meses:** inteligencia de competencia (quién gana qué), integración con el flujo de propuestas; explorar otros países con OCDS (Chile, Colombia).

---

## 13. Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| **Fuente de datos** (cambios en SEACE/OCDS) | Snapshot + ingesta robusta; múltiples fuentes; el estándar OCDS es estable |
| **Competidores establecidos** | Diferenciación por IA de matching, UX y precio; nicho desatendido (PYMEs pequeñas) |
| **Ejecución como solo founder** | IA como equipo (Claude Code, agentes); alcance acotado al MVP que ya funciona |

---

## 14. The ask

_(30 segundos con un inversionista)_: buscamos **_(monto, ej. una pre-semilla / S/ X)_** para **6 meses de runway**, con el objetivo de llegar a **100 PYMEs pagando el plan Pro** y validar **retención mensual > 80%** — el milestone que prueba que el dolor es real y recurrente.

> *"Make something people want." — Y Combinator*
