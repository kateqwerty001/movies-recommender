"""Graphical interface. Run with: streamlit run app.py"""
import streamlit as st

from recommender import recommend
from recommender.recommender import Recommendation, load_films

st.set_page_config(page_title="Film & Cartoons & Series Recommender", page_icon="🎬", layout="wide")
st.title("🎬 Film & Cartoons & Series Recommender")


@st.cache_resource(show_spinner="Loading the films...")
def load() -> None:
    load_films()


def show(recommendations: list[Recommendation]) -> None:
    for number, result in enumerate(recommendations, start=1):
        film = result.film
        year = f", {film.year}" if film.year else ""
        st.markdown(f"**{number}. {film.name}** ({film.kind}{year}) · `{result.score:.2f}`")
        if film.genres:
            st.caption(", ".join(film.genres[:4]))


load()
description = st.text_area(
    "Describe the film you would like to watch",
    placeholder="A scary story about a spaceship crew hunted by a deadly creature.",
)
if st.button("Recommend", type="primary"):
    results = recommend(description) if description.strip() else []
    if results:
        show(results)
    else:
        st.warning("No film found for the description. Describe the story with more words: who is in it, where and what happens.")
