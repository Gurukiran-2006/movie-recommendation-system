import streamlit as st
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pickle
import time

import os
print(os.getcwd())

with open('movies_data.pkl', 'rb') as file:
    movies, similarity = pickle.load(file)

# ---------------- SESSION SETUP ----------------
def get_session():
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    })
    return session

session = get_session()

# ---------------- POSTER FUNCTION ----------------
API_KEY = "api_key"

def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {"api_key": API_KEY}
    try:
        time.sleep(0.5)
        response = session.get(url, params=params, timeout=10)
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
    except Exception as e:
        print(f"API Error for ID {movie_id}: {e}")
    return None

# ---------------- RECOMMEND FUNCTION ----------------
def recommend(movie):
    movie = movie.lower().replace(" ", "").replace("-", "")
    matches = movies[movies["clean_title"].str.contains(movie, na=False)]
    if len(matches) == 0:
        return []
    movie_index = matches.index[0]
    distances = similarity[movie_index]
    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]
    recommendations = []
    for i in movies_list:
        title = movies.iloc[i[0]]["title"]
        movie_id = movies.iloc[i[0]]["id"]
        poster = fetch_poster(movie_id)
        recommendations.append((title, poster))
    return recommendations

# ---------------- UI ----------------
st.title('🎬 Movie Recommendation System')

movie_name = st.text_input("Enter movie name")

if st.button("Recommend"):
    if not movie_name.strip():
        st.warning("⚠️ Please enter a movie name first!")
    else:
        with st.spinner("Finding recommendations..."):
            recommendations = recommend(movie_name)
        if len(recommendations) == 0:
            st.error("Movie not found!")
        else:
            cols = st.columns(5)
            for index, (title, poster) in enumerate(recommendations):
                with cols[index]:
                    if poster:
                        st.image(poster, use_container_width=True)
                    else:
                        st.image("https://via.placeholder.com/500x750?text=No+Poster", use_container_width=True)
                    st.write(title)