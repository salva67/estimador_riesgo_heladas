# Frost Risk App

App de **Streamlit** para evaluar riesgo histórico de heladas agrícolas usando **datos reales de NASA POWER**.

El objetivo es apoyar la **suscripción** de lotes para:
- **trigo**: riesgo de helada en ventana típica de floración
- **maíz**: riesgo de helada temprana en ventana típica

## Qué hace

Dado un lote con:
- `lat`
- `lon`
- `cultivo`

la app:
1. descarga o reutiliza el histórico diario de `T2M_MIN` desde NASA POWER
2. asigna una **macrozona agroclimática** de Argentina usando latitud
3. define una **ventana crítica estándar** según cultivo y macrozona
4. calcula métricas históricas de helada dentro de esa ventana
5. devuelve:
   - probabilidad histórica de al menos un evento con `Tmin <= 3°C`
   - probabilidad histórica de al menos un evento con `Tmin <= 0°C`
   - score 0–100
   - categoría de riesgo
   - detalle por año y resumen técnico

## Importante

Este proyecto está pensado como **MVP técnico de underwriting**. Las ventanas por cultivo están modeladas como **supuestos por defecto** y deben ser revisadas/ajustadas por agronomía de la aseguradora.

No es un pronóstico operativo de mañana. Es una **estimación histórica de riesgo**.

---

## Arquitectura

```text
frost_risk_power_app/
├── app.py
├── requirements.txt
├── Dockerfile
├── README.md
├── .streamlit/config.toml
├── data/
│   ├── raw/
│   ├── processed/
│   └── samples/lotes_ejemplo.csv
├── scripts/
│   ├── download_point_history.py
│   └── score_points_csv.py
├── src/
│   ├── config.py
│   ├── validators.py
│   ├── data/
│   │   └── nasa_power.py
│   ├── domain/
│   │   ├── zones.py
│   │   ├── windows.py
│   │   └── risk.py
│   └── services/
│       ├── inference_service.py
│       └── batch_service.py
└── tests/
    ├── test_windows.py
    └── test_risk.py
```

---

## Requisitos

- Python 3.11+
- conexión a internet para descargar datos de NASA POWER

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

## Ejecutar la app

```bash
streamlit run app.py
```

## Ejecutar con Docker

```bash
docker build -t frost-risk-app .
docker run -p 8501:8501 frost-risk-app
```

---

## Cómo funciona la fuente de datos

El proyecto usa el endpoint diario de NASA POWER para descargar `T2M_MIN` (temperatura mínima a 2 metros) en formato JSON.

Se consulta una URL del tipo:

```text
https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MIN&community=AG&longitude=<lon>&latitude=<lat>&start=19810101&end=20251231&format=JSON&time-standard=LST
```

La primera consulta para un punto puede tardar algunos segundos. Luego queda cacheada localmente en `data/raw/power_cache/`.

---

## Supuestos agronómicos por defecto

### Trigo
Ventana crítica asociada a una **floración típica** por macrozona.

### Maíz
Ventana crítica asociada a una **helada temprana típica** por macrozona.

Estas ventanas están definidas en `src/domain/windows.py` y se pueden ajustar sin tocar el resto de la app.

---

## Carga masiva

La app permite subir un CSV con columnas:

- `id_lote`
- `lat`
- `lon`
- `cultivo`

Hay un ejemplo en:

```text
data/samples/lotes_ejemplo.csv
```

También podés correr el proceso por línea de comando:

```bash
python scripts/score_points_csv.py \
  --input data/samples/lotes_ejemplo.csv \
  --output data/processed/resultado_lotes.csv
```

---

## Archivos principales

### `app.py`
Interfaz Streamlit.

### `src/data/nasa_power.py`
Cliente NASA POWER + cache local.

### `src/domain/windows.py`
Reglas de ventanas por cultivo y macrozona.

### `src/domain/risk.py`
Cálculo de métricas y score.

### `src/services/inference_service.py`
Servicio principal de inferencia.

---

## Roadmap sugerido

1. Reemplazar macrozonas simples por polígonos reales o clusters agroclimáticos.
2. Validar/calibrar ventanas con agronomía.
3. Incorporar elevación y/o topografía.
4. Precalcular una grilla para acelerar scoring en producción.
5. Evaluar migración a AgERA5 o ERA5-Land si necesitás mayor resolución espacial.

---

## Nota técnica

La asignación de macrozonas en este MVP se hace con reglas simples de latitud y un bounding box aproximado de Argentina. Está pensada para arrancar rápido, no como versión final de underwriting.
