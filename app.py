import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(
    page_title="AHP Material Selection",
    page_icon="🏗️",
    layout="wide"
)

st.title("AHP-Based Sustainable Material Selection")

st.write(
    "Decision Support Tool for Selecting Sustainable "
    "Construction Materials Using AHP."
)

st.header("1. Select Evaluation Criteria")

criteria = [
    "Cost",
    "Embodied Carbon",
    "Waste Generation"
]

selected_criteria = st.multiselect(
    "Choose the criteria for evaluation:",
    criteria,
    default=criteria
)

st.header("2. Select Material Alternatives")

materials = st.multiselect(
    "Choose construction materials:",
    [
        "Common Brick",
        "Fly Ash Brick",
        "AAC Block"
    ],
    default=[
        "Common Brick",
        "Fly Ash Brick",
        "AAC Block"
    ]
)

st.write("### Your Selection")

st.write("**Criteria:**", selected_criteria)
st.write("**Materials:**", materials)
