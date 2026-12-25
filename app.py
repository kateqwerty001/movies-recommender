"""Graphical interface. Run with: streamlit run app.py"""
import streamlit as st

TOP_N = 5  # always show the 5 best recommendations

st.set_page_config(page_title="Film & Cartoons & Series Recommender", page_icon="🎬")
st.title("🎬 Film & Cartoons & Series Recommender")

description = st.text_area(
    "Describe the film you would like to watch",
    placeholder="A scary story about a spaceship crew hunted by a deadly creature.",
)

if st.button("Recommend", type="primary"):
    st.info(f"The top {TOP_N} recommendations will appear here.")