import streamlit as st

st.set_page_config(
    page_title="AHP Material Selection",
    page_icon="🏗️",
    layout="wide"
)

st.title("AHP-Based Sustainable Material Selection")

st.write(
    "A Decision Support Tool for Selecting Sustainable "
    "Construction Materials Using the Analytic Hierarchy Process."
)

st.subheader("Welcome")

st.info("This application will help compare construction materials based on cost, embodied carbon, and waste generation.")
