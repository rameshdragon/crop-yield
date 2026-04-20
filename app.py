import streamlit as st
import pandas as pd
import numpy as np
from model import CropYieldPredictor
import plotly.graph_objects as go

st.set_page_config(
    page_title="ICRISAT Crop Yield Predictor",
    layout="wide"
)

st.markdown("""
    <style>
    /* Hide sidebar completely */
    [data-testid="stSidebar"] { display: none; }
    [data-testid="collapsedControl"] { display: none; }

    /* App background */
    .stApp { background: #f0f7f0; }

    /* All text dark by default */
    html, body, [class*="css"] { color: #1a3d1a; }

    /* Header */
    .app-header {
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 60%, #388e3c 100%);
        padding: 2.5rem 2rem 2rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .app-header h1 {
        color: #ffffff;
        font-size: 2.4rem;
        font-weight: 700;
        margin: 0 0 0.4rem 0;
        letter-spacing: 0.5px;
    }
    .app-header p {
        color: #c8e6c9;
        font-size: 1rem;
        margin: 0;
    }

    /* Section labels */
    h2, h3 { color: #1b5e20 !important; }

    /* Input labels */
    label, .stSlider label, .stSelectbox label,
    .stNumberInput label { color: #2e7d32 !important; font-weight: 600; }

    /* Slider track */
    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background: #2e7d32 !important;
    }

    /* Primary button */
    .stButton > button[kind="primary"] {
        background: #2e7d32 !important;
        color: #ffffff !important;
        border: none !important;
        font-size: 1.1rem;
        font-weight: 700;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
    }
    .stButton > button[kind="primary"]:hover {
        background: #1b5e20 !important;
    }

    /* Cards for input sections */
    .input-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #c8e6c9;
        margin-bottom: 1rem;
    }

    /* Result box */
    .result-box {
        border-radius: 14px;
        padding: 2rem;
        text-align: center;
        margin: 1.5rem 0;
        color: #ffffff;
    }
    .result-box .label { font-size: 1rem; opacity: 0.9; margin-bottom: 0.3rem; }
    .result-box .value { font-size: 3rem; font-weight: 800; margin-bottom: 0.4rem; }
    .result-box .advice { font-size: 1rem; opacity: 0.9; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #ffffff;
        border: 1px solid #c8e6c9;
        border-radius: 10px;
        padding: 1rem;
    }
    [data-testid="metric-container"] label { color: #2e7d32 !important; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] { color: #1b5e20 !important; font-weight: 700; }

    /* Divider */
    hr { border-color: #c8e6c9; }

    /* Info boxes */
    .stAlert { border-left-color: #2e7d32 !important; background: #e8f5e9 !important; }
    .stAlert p, .stAlert div, .stAlert span { color: #1b5e20 !important; font-weight: 500; }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_predictor():
    predictor = CropYieldPredictor()
    try:
        predictor.load_models()
    except FileNotFoundError:
        st.warning("Training models for the first time...")
        predictor.train()
    return predictor

predictor = load_predictor()

st.markdown("""
    <div class="app-header">
        <h1>ICRISAT Crop Yield Prediction</h1>
        <p>Machine Learning-Based Agricultural Yield Forecasting for Semi-Arid Tropics</p>
    </div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### Crop & Location")
    crop_type = st.selectbox(
        "Crop Type",
        options=['Sorghum', 'Millet', 'Chickpea', 'Groundnut', 'Pigeon Pea'],
    )
    col_lat, col_lon = st.columns(2)
    with col_lat:
        latitude = st.number_input("Latitude (°)", min_value=10.0, max_value=25.0, value=17.4, step=0.1)
    with col_lon:
        longitude = st.number_input("Longitude (°)", min_value=70.0, max_value=85.0, value=78.5, step=0.1)

    st.markdown("### Soil Properties")
    nitrogen = st.slider("Nitrogen (N) — kg/ha", min_value=20.0, max_value=80.0, value=50.0, step=1.0)
    phosphorus = st.slider("Phosphorus (P) — kg/ha", min_value=10.0, max_value=60.0, value=35.0, step=1.0)
    potassium = st.slider("Potassium (K) — kg/ha", min_value=10.0, max_value=50.0, value=30.0, step=1.0)
    ph = st.slider("Soil pH", min_value=5.5, max_value=8.5, value=6.5, step=0.1)
    organic_carbon = st.slider("Organic Carbon (%)", min_value=0.2, max_value=2.0, value=1.0, step=0.1)
    moisture = st.slider("Soil Moisture (%)", min_value=10.0, max_value=40.0, value=25.0, step=1.0)

with col2:
    st.markdown("### Environmental Factors")
    rainfall = st.slider("Annual Rainfall (mm)", min_value=400.0, max_value=1200.0, value=800.0, step=10.0)
    temperature = st.slider("Average Temperature (°C)", min_value=20.0, max_value=35.0, value=27.0, step=0.5)

    st.markdown("---")
    predict_button = st.button("Predict Crop Yield", use_container_width=True, type="primary")

    if predict_button:
        with st.spinner("Analyzing data..."):
            input_data = {
                'nitrogen': nitrogen, 'phosphorus': phosphorus, 'potassium': potassium,
                'ph': ph, 'organic_carbon': organic_carbon, 'moisture': moisture,
                'latitude': latitude, 'longitude': longitude,
                'rainfall': rainfall, 'temperature': temperature, 'crop_type': crop_type
            }
            result = predictor.predict(input_data)

        yield_val = result['ensemble_prediction']
        yield_bags = int(yield_val / 50)
        yield_quintals = yield_val / 100

        if yield_val < 1200:
            yield_label = "Poor Yield"
            box_bg = "#b71c1c"
            yield_advice = "Below average — review soil nutrients and water supply."
        elif yield_val < 2000:
            yield_label = "Average Yield"
            box_bg = "#e65100"
            yield_advice = "Moderate harvest expected. Small improvements can help."
        elif yield_val < 3000:
            yield_label = "Good Yield"
            box_bg = "#2e7d32"
            yield_advice = "Good harvest expected. Keep up current practices."
        else:
            yield_label = "Excellent Yield"
            box_bg = "#1b5e20"
            yield_advice = "Excellent conditions — expect a bumper crop!"

        st.markdown(f"""
            <div class="result-box" style="background: {box_bg};">
                <div class="label">{yield_label}</div>
                <div class="value">{yield_val:.0f} kg/hectare</div>
                <div class="advice">{yield_advice}</div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("### What this means for you")
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Bags (50 kg each)", f"~{yield_bags} bags")
        with m2:
            st.metric("Quintals / hectare", f"~{yield_quintals:.1f} qtl")
        with m3:
            st.metric("Soil Quality Score", f"{result['soil_quality']:.1f} / 100")

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=result['soil_quality'],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Soil Quality Index", 'font': {'size': 18, 'color': '#1b5e20'}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#2e7d32"},
                'bar': {'color': "#2e7d32"},
                'bgcolor': "#f0f7f0",
                'borderwidth': 1,
                'bordercolor': "#c8e6c9",
                'steps': [
                    {'range': [0, 33], 'color': '#ffebee'},
                    {'range': [33, 66], 'color': '#fff9c4'},
                    {'range': [66, 100], 'color': '#e8f5e9'}
                ],
            }
        ))
        fig.update_layout(
            height=280,
            margin=dict(l=20, r=20, t=50, b=10),
            paper_bgcolor="#f0f7f0",
            font={'color': "#1b5e20", 'family': "Arial"}
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Recommendations")
        recs = []
        if result['soil_quality'] < 50:
            recs.append("Soil quality is below optimal. Add organic matter and balanced fertilizers.")
        elif result['soil_quality'] < 70:
            recs.append("Soil quality is moderate. Minor improvements in nutrient balance recommended.")
        else:
            recs.append("Excellent soil quality! Maintain current soil management practices.")
        if ph < 6.0:
            recs.append("Soil is acidic. Consider lime application to raise pH.")
        elif ph > 7.5:
            recs.append("Soil is alkaline. Consider sulfur application to lower pH.")
        if nitrogen < 40:
            recs.append("Low nitrogen levels. Consider nitrogen-rich fertilizers or legume rotation.")
        if moisture < 20:
            recs.append("Low soil moisture. Ensure adequate irrigation during growing season.")
        if rainfall < 600:
            recs.append("Low rainfall area. Drought-resistant varieties recommended.")
        for rec in recs:
            st.info(rec)

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #4caf50; padding: 1rem; font-size: 0.9rem;'>
        ICRISAT Crop Yield Prediction System &nbsp;|&nbsp; Random Forest Model &nbsp;|&nbsp; Semi-Arid Tropics
    </div>
""", unsafe_allow_html=True)
