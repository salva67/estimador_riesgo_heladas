from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from src.services.batch_service import score_points_dataframe
from src.services.inference_service import evaluate_lot
from src.validators import parse_md


st.set_page_config(
    page_title="Riesgo de Heladas | Underwriting",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("❄️ Riesgo histórico de heladas para suscripción agrícola")
st.caption(
    "Motor de evaluación histórica con NASA POWER + reglas fenológicas zonales por defecto."
)

with st.sidebar:
    st.header("Parámetros")
    start_year = st.number_input("Año inicial", min_value=1981, max_value=datetime.utcnow().year, value=1981)
    end_year = st.number_input("Año final", min_value=1981, max_value=datetime.utcnow().year, value=datetime.utcnow().year)
    require_coverage = st.slider("Cobertura mínima por ventana (%)", 50, 100, 70, 5)
    coverage_ratio = require_coverage / 100.0
    severe_threshold = st.number_input("Umbral severo (°C)", value=0.0, step=0.5)
    main_threshold = st.number_input("Umbral principal (°C)", value=3.0, step=0.5)

    st.markdown("---")
    st.info(
        "La primera consulta por punto descarga el histórico desde NASA POWER y luego lo deja cacheado localmente."
    )


tab1, tab2, tab3 = st.tabs(["Evaluación individual", "Carga masiva CSV", "Metodología"])

with tab1:
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        lat = st.number_input("Latitud", value=-34.60, format="%.6f")
    with col2:
        lon = st.number_input("Longitud", value=-61.20, format="%.6f")
    with col3:
        cultivo = st.selectbox("Cultivo", ["trigo", "maiz"])

    with st.expander("Opcional: sobrescribir ventana crítica"):
        custom_window = st.checkbox("Usar ventana manual")
        c1, c2 = st.columns(2)
        with c1:
            custom_start = st.text_input("Inicio ventana (MM-DD)", value="")
        with c2:
            custom_end = st.text_input("Fin ventana (MM-DD)", value="")

    if st.button("Evaluar lote", type="primary"):
        result = None
        try:
            overrides = None
            if custom_window and custom_start and custom_end:
                parse_md(custom_start)
                parse_md(custom_end)
                overrides = {"start_md": custom_start, "end_md": custom_end, "description": "ventana manual"}

            with st.spinner("Consultando histórico y calculando riesgo..."):
                result = evaluate_lot(
                    lat=lat,
                    lon=lon,
                    cultivo=cultivo,
                    start_year=int(start_year),
                    end_year=int(end_year),
                    event_threshold=float(main_threshold),
                    severe_threshold=float(severe_threshold),
                    coverage_ratio=float(coverage_ratio),
                    window_override=overrides,
                )
        except Exception as exc:
            st.error(str(exc))

        if result is not None:
            top1, top2, top3, top4 = st.columns(4)
            top1.metric("Prob. evento <= principal", f"{result['metrics']['prob_event_main']:.1%}")
            top2.metric("Prob. evento <= severo", f"{result['metrics']['prob_event_severe']:.1%}")
            top3.metric("Score", f"{result['metrics']['score']:.1f}")
            top4.metric("Categoría", result['metrics']['category'].upper())

            st.markdown("### Resumen técnico")
            left, right = st.columns([1, 1])
            with left:
                st.json(
                    {
                        "macrozona": result["context"]["macrozone"],
                        "ventana": result["context"]["window"],
                        "fuente": result["context"]["source"],
                        "años_evaluados": result["metrics"]["n_years_evaluated"],
                    }
                )
            with right:
                st.write("**Explicación**")
                for item in result["explanation"]:
                    st.write(f"- {item}")

            st.markdown("### Punto consultado")
            st.map(pd.DataFrame({"lat": [lat], "lon": [lon]}), zoom=6)

            st.markdown("### Resumen mensual histórico")
            monthly = result["monthly_summary"]
            st.dataframe(monthly, use_container_width=True)
            if not monthly.empty:
                plot_df = monthly.set_index("month_name")[["pct_days_le_main", "pct_days_le_severe"]]
                st.bar_chart(plot_df)

            st.markdown("### Detalle por año")
            st.dataframe(result["yearly_detail"], use_container_width=True)

            csv_bytes = result["yearly_detail"].to_csv(index=False).encode("utf-8")
            st.download_button(
                "Descargar detalle anual CSV",
                data=csv_bytes,
                file_name=f"detalle_heladas_{cultivo}_{lat:.4f}_{lon:.4f}.csv",
                mime="text/csv",
            )

with tab2:
    st.write("Subí un CSV con columnas `id_lote`, `lat`, `lon`, `cultivo`.")
    uploaded = st.file_uploader("CSV de lotes", type=["csv"])

    if uploaded is not None:
        input_df = pd.read_csv(uploaded)
        st.dataframe(input_df.head(), use_container_width=True)

        if st.button("Procesar archivo"):
            try:
                with st.spinner("Procesando lotes..."):
                    scored = score_points_dataframe(
                        input_df,
                        start_year=int(start_year),
                        end_year=int(end_year),
                        event_threshold=float(main_threshold),
                        severe_threshold=float(severe_threshold),
                        coverage_ratio=float(coverage_ratio),
                    )
                st.success(f"Se procesaron {len(scored)} filas")
                st.dataframe(scored, use_container_width=True)
                st.download_button(
                    "Descargar resultado CSV",
                    data=scored.to_csv(index=False).encode("utf-8"),
                    file_name="resultado_lotes.csv",
                    mime="text/csv",
                )
            except Exception as exc:
                st.error(str(exc))

with tab3:
    st.markdown(
        """
### Qué calcula esta app

Para cada lote, la app descarga el histórico diario de **temperatura mínima** (`T2M_MIN`) desde NASA POWER,
selecciona una **ventana crítica** según cultivo y macrozona, y calcula métricas históricas de helada.

### Inputs mínimos
- latitud
- longitud
- cultivo

### Output principal
- probabilidad histórica de al menos 1 evento de helada dentro de la ventana
- score 0–100
- categoría cualitativa

### Supuestos del MVP
- Las macrozonas se asignan por reglas simples de latitud dentro de Argentina.
- Las ventanas por cultivo son valores por defecto de underwriting y deben validarse técnicamente.
- El resultado es un **riesgo histórico**; no es un pronóstico de corto plazo.
        """
    )
