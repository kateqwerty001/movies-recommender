"""Graphical interface. Run with: streamlit run app.py"""
import streamlit as st

import config
from recommender import recommend
from recommender.recommender import load_films

st.set_page_config(page_title="Film & Cartoons & Series Recommender", page_icon="🎬")
st.title("🎬 Film & Cartoons & Series Recommender")


@st.cache_resource(show_spinner="Loading the films...")
def load() -> None:
    load_films()


load()

description = st.text_area(
    "Describe the film you would like to watch",
    placeholder="A scary story about a spaceship crew hunted by a deadly creature.",
)

if st.button("Recommend", type="primary"):
    with st.spinner("Looking for the films..."):
        results = [result for result in recommend(description) if result.score > 0]
    if not results:
        st.warning("No film found. Try to describe the story with more words: who is in it, where and what happens.")
    for number, result in enumerate(results, start=1):
        film = result.film
        year = f", {film.year}" if film.year else ""
        st.subheader(f"{number}. {film.name}")
        st.caption(f"{film.kind.capitalize()}{year}")
        if film.genres:
            st.write(", ".join(film.genres[:5]))
        st.progress(min(result.score, 1.0), text=f"Match: {result.score:.0%}")
