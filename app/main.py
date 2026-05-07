import streamlit as st
import plotly.express as px
from data_cleaner import load_and_preprocess
from analytics import calculate_global_metrics, get_performance_by_segment

st.set_page_config(page_title="Marketing Pipeline Dashboard", layout="wide")

st.title("📊 Marketing Performance Dashboard")

# Chemin vers les données (ou via file_uploader)
DATA_PATH = "app/data/marketing_clean.csv"

try:
    df = load_and_preprocess(DATA_PATH)
    
    # --- SECTION 1 : KPIs ---
    users, cr, rr = calculate_global_metrics(df)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Unique Users", f"{users:,}")
    col2.metric("Conv. Rate", f"{cr:.2f}%")
    col3.metric("Retention Rate", f"{rr:.2f}%")

    st.divider()

    # --- SECTION 2 : VISUALISATION ---
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Conversion par Canal")
        channel_data = get_performance_by_segment(df, 'marketing_channel')
        fig = px.bar(channel_data, x='marketing_channel', y='converted', 
                     color='converted', labels={'converted': 'CR (%)'})
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Performance A/B Test (Variantes)")
        variant_data = get_performance_by_segment(df, 'variant')
        fig2 = px.pie(variant_data, names='variant', values='converted', hole=0.5)
        st.plotly_chart(fig2, use_container_width=True)

except FileNotFoundError:
    st.error(f"Fichier non trouvé dans {DATA_PATH}. Assurez-vous que le pipeline a bien déposé le fichier.")