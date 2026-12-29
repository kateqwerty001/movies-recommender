"""Graphical interface. Run with: streamlit run app.py"""
import streamlit as st

import config
from recommender import Recommendation, friends, load_films, recommend, trust
from users import load_users

st.set_page_config(page_title="Film & Cartoons & Series Recommender", layout="wide")
st.markdown("<style>html { font-size: 14px; } h1 { font-size: 1.8rem !important; } h3 { font-size: 1.1rem !important; }</style>",
            unsafe_allow_html=True)
st.title("Film & Cartoons & Series Recommender")


@st.cache_resource(show_spinner="Loading the films...")
def load() -> list:
    load_films()
    return load_users()


@st.cache_resource(show_spinner=False)
def recommend_cached(user_name: str, description: str, use_friends: bool, weights: tuple) -> list[Recommendation]:
    user = next(user for user in users if user.name == user_name)
    return recommend(user, users, description, use_friends, weights)


def show(recommendations: list[Recommendation]) -> None:
    for number, result in enumerate(recommendations, start=1):
        film = result.film
        year = f", {film.year}" if film.year else ""
        st.markdown(f"**{number}. {film.name}** ({film.kind}{year}) · `{result.score:.2f}`")
        if film.genres:
            st.caption(", ".join(film.genres[:4]))


users = load()
names = [user.name for user in users]

menu, first_column, second_column = st.columns([1.2, 2, 2], gap="large")

with menu:
    with st.container(border=True):
        st.subheader("Request")
        description = st.text_area(
            "Description",
            placeholder="Describe the film you would like to watch, e.g. a story about a journey and a mysterious creature.",
            height=120,
            label_visibility="collapsed",
        )

    with st.container(border=True):
        st.subheader("Score")
        st.caption("Drag the two handles to split the score between three parts.")
        first_handle, second_handle = st.slider(
            "Split", 0.0, 1.0,
            (config.WEIGHT_OF_QUERY, config.WEIGHT_OF_QUERY + config.WEIGHT_OF_LIKED_FILMS),
            step=0.05, label_visibility="collapsed",
        )
        weights = (first_handle, second_handle - first_handle, 1.0 - second_handle)
        st.markdown(f"- **Query:** {weights[0]:.0%}\n- **Liked films (plus):** {weights[1]:.0%}\n"
                    f"- **Disliked films (minus):** {weights[2]:.0%}")
        use_friends = st.checkbox("Use the films of trusted friends", value=True)

    requested = st.button("Recommend", type="primary", use_container_width=True)

for column, number, index in ((first_column, 1, 0), (second_column, 2, 4)):
    with column:
        name = st.selectbox(f"User {number}", names, index=index, key=f"user{number}")
        user = next(user for user in users if user.name == name)
        st.caption(f"{len(user.likes)} liked · {len(user.dislikes)} disliked films")
        if use_friends:
            trusted = friends(user, users)
            st.markdown("**Friends (trust):**")
            st.markdown("\n".join(f"- {friend.name} — **{value:.2f}**" for friend, value in trusted) or "- none")
        if requested:
            if not description.strip():
                st.warning("Write a description first.")
                continue
            with st.spinner("Searching..."):
                results = recommend_cached(name, description, use_friends, weights)
            if results:
                show(results)
            else:
                st.warning("No film found. Describe the story with more words: who is in it, where and what happens.")

with st.expander("Trust between all users (cosine of the genre tastes)"):
    st.dataframe({"": names, **{other.name: [round(trust(user, other), 2) if user != other else 1.0 for user in users]
                                for other in users}}, hide_index=True)
