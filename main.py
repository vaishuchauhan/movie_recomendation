import os
import requests
import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w200"

@st.cache_data
def fetch_genre_map():
    res = requests.get(f"{BASE_URL}/genre/movie/list?api_key={API_KEY}&language=en-US")
    genres = res.json().get("genres", [])
    return {g["id"]: g["name"] for g in genres}

@st.cache_data
def fetch_movies():
    genre_map = fetch_genre_map()
    titles, genres, posters, ids = [], [], [], []

    for page in range(1, 6):  # fetch 100 movies (20 per page)
        res = requests.get(f"{BASE_URL}/movie/popular?api_key={API_KEY}&language=en-US&page={page}")
        for movie in res.json().get("results", []):
            titles.append(movie["title"])
            genres.append(" ".join([genre_map.get(g, "") for g in movie["genre_ids"]]))
            posters.append(IMAGE_URL + movie["poster_path"] if movie.get("poster_path") else None)
            ids.append(movie["id"])

    return pd.DataFrame({"title": titles, "genre": genres, "poster": posters, "id": ids})

# Load data
movies = fetch_movies()

# Build similarity matrix
cv = CountVectorizer()
matrix = cv.fit_transform(movies["genre"])
similarity = cosine_similarity(matrix)

def recommend(movie_name):
    index = movies[movies["title"] == movie_name].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])[1:6]
    return [movies.iloc[i[0]] for i in distances]

# UI
st.title("🎬 Movie Recommendation System")
movie_name = st.selectbox("Select a movie", movies["title"].values)

# Show selected movie poster
selected = movies[movies["title"] == movie_name].iloc[0]
if selected["poster"]:
    col1, col2 = st.columns([1, 4])
    with col1:
        st.image(selected["poster"])
    with col2:
        st.subheader(selected["title"])
        st.caption(f"Genre: {selected['genre']}")

if st.button("Recommend"):
    recommendations = recommend(movie_name)
    st.subheader("Recommended Movies:")
    cols = st.columns(5)
    for col, movie in zip(cols, recommendations):
        with col:
            if movie["poster"]:
                st.image(movie["poster"])
            st.caption(movie["title"])
