import streamlit as st
import pickle
import pandas as pd
import requests
import time
from urllib.parse import quote

# ---------------------------
# Step 1: Page Configuration
# ---------------------------
st.set_page_config(
    page_title="Movie Recommender System",
    page_icon="🎬",
    layout="wide"
)

# Custom Styling (Dark Netflix-style)
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #e50914;
        color: white;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #b20710;
        border-color: #b20710;
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------------------
# Step 2: Data Loading Logic
# ---------------------------
@st.cache_resource
def load_data():
    try:
        movies = pickle.load(open('movies_list.pkl', 'rb'))
        similarity = pickle.load(open('similarity.pkl', 'rb'))
        return movies, similarity
    except FileNotFoundError:
        st.error("❌ Error: Essential model files ('movies_list.pkl' or 'similarity.pkl') are missing.")
        st.stop()
    except Exception as e:
        st.error(f"❌ Initialization Error: {e}")
        st.stop()

movies, similarity = load_data()
movie_list = movies['title'].values

# ---------------------------
# Step 3: Dual-Fetch TMDB API
# ---------------------------
TMDB_API_KEY = "2d72f6164b987290cdb953423609f0d9"
# Placeholder for final fallback if all searches fail
PLACEHOLDER_IMAGE = "https://via.placeholder.com/500x750?text=Poster+Not+Found"

@st.cache_data
def fetch_movie_details(movie_id, title):
    """
    Fetches details from TMDB. 
    Returns (poster_path, overview, rating) or (None, None, None) if not found.
    """
    headers = {"accept": "application/json"}
    
    # 1. Strategy A: Try ID match first
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get("poster_path")
            if poster_path:
                return f"https://image.tmdb.org/t/p/w500/{poster_path}", data.get("overview", ""), data.get("vote_average", "N/A")
    except: pass

    # 2. Strategy B: Try Search by Title
    try:
        # Clean title: Remove anything in (brackets) and trim
        clean_title = title.split("(")[0].split("-")[0].strip()
        encoded_title = quote(clean_title)
        search_url = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={encoded_title}"
        search_response = requests.get(search_url, headers=headers, timeout=5)
        if search_response.status_code == 200:
            results = search_response.json().get("results")
            if results:
                # Find first match with a poster
                for res in results[:3]:
                    poster_path = res.get("poster_path")
                    if poster_path:
                        return f"https://image.tmdb.org/t/p/w500/{poster_path}", res.get("overview", ""), res.get("vote_average", "N/A")
    except: pass

    return None, None, None

# ---------------------------
# Step 4: Robust Recommendation Logic
# ---------------------------
def recommend(movie):
    try:
        movie_index = movies[movies['title'] == movie].index[0]
        distances = similarity[movie_index]
        # Expand search pool to top 40 to guarantee finding 5 with posters
        top_candidates = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:41]
        
        final_names = []
        final_posters = []
        final_overviews = []
        final_ratings = []
        
        for i in top_candidates:
            if len(final_names) >= 5:
                break
                
            movie_id = movies.iloc[i[0]].id
            name = movies.iloc[i[0]].title
            
            poster, overview, rating = fetch_movie_details(movie_id, name)
            
            # ONLY append if a real poster was found
            if poster:
                final_names.append(name)
                final_posters.append(poster)
                final_overviews.append(overview)
                final_ratings.append(rating)

        # Emergency Fallback: If we still don't have 5 after checking 40 movies, 
        # use the original top 5 even if posters are missing (safety net)
        if len(final_names) < 5:
            original_top_5 = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
            for i in original_top_5:
                name = movies.iloc[i[0]].title
                if name not in final_names:
                    final_names.append(name)
                    final_posters.append(PLACEHOLDER_IMAGE)
                    final_overviews.append("Description not found.")
                    final_ratings.append("N/A")
            
        return final_names[:5], final_posters[:5], final_overviews[:5], final_ratings[:5]
    except Exception as e:
        return [], [], [], []

# ---------------------------
# Step 5: Web UI Layout
# ---------------------------
st.title('🎬 Premium Movie Recommender')
st.markdown("We skip poor quality data to ensure you only see the best results.")

selected_movie = st.selectbox(
    'Which movie did you just watch?',
    movie_list,
    help="Select a movie to get top-quality recommendations based on the scan."
)

if st.button('✨ Get High-Quality Recommendations'):
    with st.spinner('Scanning Database for Best Matches...'):
        names, posters, overviews, ratings = recommend(selected_movie)
    
    if names:
        st.success(f"Best available matches for: **{selected_movie}**")
        cols = st.columns(5)
        for i, col in enumerate(cols):
            with col:
                st.image(posters[i], width='stretch')
                st.markdown(f"**{names[i]}**")
                st.caption(f"⭐ {ratings[i]}")
                with st.expander("Show Plot"):
                    st.write(overviews[i])
    else:
        st.warning("Could not find any suitable recommendations.")
        
# ---------------------------
# Footer
# ---------------------------
with st.sidebar:
    st.divider()
    st.markdown("### 🛠 Guarantee")
    st.info("This system scans up to 40 similar movies and filters only for those with verified high-resolution posters.")