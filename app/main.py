import streamlit as st
import plotly.express as px
from data_cleaner import load_and_preprocess
from analytics import calculate_global_metrics, get_performance_by_segment

st.set_page_config(page_title="Marketing Dashboard", layout="wide")

st.title("📊 Marketing Performance Dashboard")

DATA_PATH = "data/csv/marketing_clean.csv"

try:
    df = load_and_preprocess(DATA_PATH)

    st.success("Pipeline data loaded successfully")

    # KPIs
    users, cr, rr = calculate_global_metrics(df)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Users", f"{users:,}")
    col2.metric("Conversion Rate", f"{cr:.2f}%")
    col3.metric("Retention Rate", f"{rr:.2f}%")

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Conversion par Canal")
        channel_data = get_performance_by_segment(df, "marketing_channel")

        fig = px.bar(
            channel_data,
            x="marketing_channel",
            y="converted",
            color="marketing_channel"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Performance A/B Test")
        variant_data = get_performance_by_segment(df, "variant")

        fig2 = px.pie(
            variant_data,
            names="variant",
            values="converted",
            hole=0.5
        )
        st.plotly_chart(fig2, use_container_width=True)

except FileNotFoundError:
    st.error(
        "Fichier marketing_clean.csv introuvable. "
        "Exécute le pipeline Airflow d'abord."
    )