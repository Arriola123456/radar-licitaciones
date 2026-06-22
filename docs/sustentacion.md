# Guion de sustentación (7 min + 3 min Q&A)

Cronómetro al frente. Practícalo 2 veces. El **demo en vivo es obligatorio** — ten
el video de respaldo abierto en otra pestaña por si falla internet.

## Estructura (minuto a minuto)

| Tiempo | Sección | Qué decir (idea fuerza) |
|---|---|---|
| 0:00–1:00 | **Problema** | "El Estado peruano convocó **S/ 166 mil millones** en 2026 en **83.634 licitaciones**. Las PYMEs que le venden no tienen quién revise SEACE a diario — y se les pasan ventas que valen miles de soles." |
| 1:00–4:30 | **Solución + DEMO EN VIVO** | "Radar te avisa de las licitaciones que calzan con tu rubro." → *(haz el demo, ver abajo)* |
| 4:30–5:30 | **Mercado & modelo** | "**130.080 empresas** ya participan en licitaciones. Cobramos S/99/mes (Pro) y S/399 (Empresa); margen ~99% porque la data es pública." |
| 5:30–6:30 | **Tracción & ask** | "Mercado validado con el dato oficial; existen servicios pagados (la gente ya paga). Buscamos llegar a 100 PYMEs pagando en 6 meses." |
| 6:30–7:00 | **Cierre** | "No vendemos data; vendemos que **no se te pase ninguna venta**." |

## Demo en vivo — orden exacto de clics
1. Abre la **URL pública** (Streamlit).
2. Clic en el chip **"construcción de obras y pistas"**.
3. Señala en una tarjeta: la **entidad**, el **monto (S/)**, los **días para el cierre** (🟠 si es urgente) y el **link a las bases en SEACE**.
4. Clic en **"🔔 Activar alerta"** → muestra la **vista previa de la alerta** ("esto te llega a diario").
5. Clic en otro chip, **"servicio de limpieza"** → resultados totalmente distintos **al instante**. Cierra con: "todo esto es data oficial, en vivo".

> Plan B: si cae internet o el deploy, reproduce el **video de respaldo** (en `docs/`).

## Preguntas difíciles (y tu respuesta)

- **"¿Por qué no lo hace ChatGPT?"** → "ChatGPT no monitorea SEACE 24/7 ni te avisa. Esto es vigilancia continua + matching a tu rubro + plazos, no una respuesta de una sola vez. Además ChatGPT te inventa los datos; yo los traigo del dato oficial OCDS."
- **"La data es gratis, ¿qué vendes?"** → "No vendo el dato; vendo que no se te pase la venta: alertas filtradas a tu rubro, a tiempo, con la fecha de cierre. Es un flujo de trabajo, no una consulta."
- **"¿Quién es el cliente?"** → "PYMEs proveedoras del Estado e estudios contables que las asesoran. Un señor con un solo contrato no; quien hace esto a volumen, sí."
- **"¿De dónde sale la data?"** → "Del portal de Contrataciones Abiertas del Perú, estándar OCDS, oficial. La ingiero a diario (`tools/extract_convocatorias.py`)."
- **"¿Y si SEACE/OCDS cambia?"** → "El estándar OCDS es estable; y la arquitectura permite múltiples fuentes."
- **"¿Competencia?"** → "Existen servicios de alertas pagados — eso valida que el mercado paga. Nos diferenciamos por matching con IA, mejor UX y precio."
- **"¿Cómo evitas alucinaciones?"** → "El monto y la fecha vienen del dato oficial; el LLM solo interpreta el rubro y explica el match, nunca inventa cifras."

## Si te piden "explica / modifica el código en vivo"
Flujo de datos: **pregunta → `ai/matcher.expandir_perfil` (IA) → `backend/convocatorias.buscar` (ranking) → `ai/matcher.explicar` (IA) → tarjetas en `app.py`**.

| Archivo | Qué hace |
|---|---|
| `app.py` | Interfaz: input, filtros, tarjetas, métricas, alerta |
| `backend/convocatorias.py` | `buscar()` filtra por palabras clave + monto y rankea; `dias_para_cierre()` |
| `ai/matcher.py` | Llama al LLM (formato OpenAI/Groq) para expandir el rubro y explicar el match; respaldo por palabras clave |
| `tools/extract_convocatorias.py` | Ingesta del dataset OCDS → `data/convocatorias.json` |

**Cambio en vivo fácil (ten 1-2 listos):**
- Subir de 20 a 30 resultados: en `app.py`, `buscar(..., limite=20)` → `limite=30`.
- Cambiar el umbral de "urgente": en `app.py`, `dias <= 7` → `dias <= 5`.
- Mostrar la fecha de inicio en la tarjeta: agregar `r.get("inicio")` al `meta`.
