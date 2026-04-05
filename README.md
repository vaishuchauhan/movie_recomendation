# 🎬 Movie Recommendation System — Full Documentation

A beginner-friendly explanation of how this project works, what tools were used, and why.

---

## What Does This App Do?

This app connects to a **real movie database (TMDB)** and fetches 100 popular movies automatically.
You pick a movie you like, click **Recommend**, and it shows you **5 similar movies** with their posters — based on matching genres.

For example: if you pick **"Avatar"**, it will recommend other Action or Sci-Fi movies — because they share similar genres.

---

## How to Run the App

You only need to run **one file** — the setup script does everything for you:

### On Windows:
Double-click `setup.bat` or run it in your terminal:

```bash
setup.bat
```

It will automatically:
1. Install all required libraries
2. Ask you to paste your TMDB API key and save it
3. Launch the app in your browser

---

## What is a TMDB API Key?

TMDB (The Movie Database) is a free website that provides movie data.
To use it, you need a free API key (like a password that lets your app talk to their database).

**How to get one:**
1. Go to https://www.themoviedb.org/settings/api
2. Sign up for a free account
3. Request an API key — it's approved instantly
4. Paste it when `setup.bat` asks for it

---

## Tools & Libraries Used

### 1. `streamlit`
**What it is:** A tool that turns a Python script into a website/app — no web design knowledge needed.

**Why we used it:** Gives us a real interactive webpage with dropdowns, buttons, images, and styled text — all written in Python.

---

### 2. `pandas`
**What it is:** A tool for working with tables of data (like Excel, but in Python).

**Why we used it:** The movie data fetched from TMDB is stored as a table. Pandas makes it easy to look up rows, filter data, and access specific columns.

---

### 3. `scikit-learn` (sklearn)
**What it is:** A machine learning library. We use two specific tools from it:

- **`CountVectorizer`** — Converts text (like genre names) into numbers so a computer can understand and compare them.
- **`cosine_similarity`** — Measures how "similar" two movies are based on those numbers.

**Why we used it:** Computers can't directly compare words like "Action" and "Sci-Fi". We turn them into numbers first, then measure how close those numbers are to each other.

---

### 4. `requests`
**What it is:** A tool for making web requests — like fetching data from a website or API.

**Why we used it:** We use it to call the TMDB API and download the list of popular movies, their genres, and poster images.

---

### 5. `python-dotenv`
**What it is:** A tool that reads secret values (like API keys) from a `.env` file.

**Why we used it:** Instead of writing your API key directly in the code (which is unsafe), we store it in a separate `.env` file. This keeps your key private and out of your code.

---

## How the Code Works — Step by Step

### Step 1: Loading the API Key Safely

```python
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
```

`load_dotenv()` reads the `.env` file and loads your API key into the app.
`os.getenv(...)` retrieves it by name. This way your key never appears in the code itself.

---

### Step 2: Fetching Real Movies from TMDB

```python
@st.cache_data
def fetch_movies():
    for page in range(1, 6):
        res = requests.get(f"{BASE_URL}/movie/popular?api_key={API_KEY}&page={page}")
        ...
```

This function calls the TMDB API 5 times (pages 1–5), getting 20 movies per page = **100 real popular movies**.

`@st.cache_data` means the app only fetches movies **once** — it remembers the result so it doesn't re-download every time you click something.

Each movie gives us:
- Title
- Genre(s)
- Poster image URL

---

### Step 3: Converting Genres into Numbers

```python
cv = CountVectorizer()
matrix = cv.fit_transform(movies["genre"])
```

`CountVectorizer` reads all the genre words across all movies and builds a vocabulary.
Then it converts each movie's genre into a row of numbers.

**Example (simplified):**

| Movie    | action | sci-fi | romance | drama |
|----------|--------|--------|---------|-------|
| Avatar   | 1      | 1      | 0       | 0     |
| Titanic  | 0      | 0      | 1       | 1     |
| Iron Man | 1      | 1      | 0       | 0     |

Now the computer can "see" that Avatar and Iron Man are very similar (both have action + sci-fi).

---

### Step 4: Measuring Similarity

```python
similarity = cosine_similarity(matrix)
```

Compares every movie against every other movie and gives a score between **0 and 1**:
- **1.0** = identical genres
- **0.0** = completely different genres

---

### Step 5: The Recommendation Function

```python
def recommend(movie_name):
    index = movies[movies["title"] == movie_name].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])[1:6]
    return [movies.iloc[i[0]] for i in distances]
```

1. Find the selected movie's row number in the table
2. Get its similarity scores against all other movies
3. Sort from highest to lowest
4. Skip the first result (the movie itself — always 100% similar to itself)
5. Return the next 5 most similar movies

---

### Step 6: The Web Interface (Streamlit UI)

```python
st.title("🎬 Movie Recommendation System")
movie_name = st.selectbox("Select a movie", movies["title"].values)
```

Shows a dropdown with all 100 movie titles.

```python
col1, col2 = st.columns([1, 4])
with col1:
    st.image(selected["poster"])
with col2:
    st.subheader(selected["title"])
    st.caption(f"Genre: {selected['genre']}")
```

When you select a movie, it shows its **poster image** and **genre** right away.

```python
if st.button("Recommend"):
    cols = st.columns(5)
    for col, movie in zip(cols, recommendations):
        with col:
            st.image(movie["poster"])
            st.caption(movie["title"])
```

When you click **Recommend**, it shows 5 recommended movies side by side, each with a poster and title.

---

## Full Flow Summary

```
setup.bat runs
        ↓
Installs libraries + saves API key to .env
        ↓
App starts → fetches 100 movies from TMDB
        ↓
User picks a movie from the dropdown
        ↓
App shows the selected movie's poster and genre
        ↓
User clicks Recommend
        ↓
App finds the 5 most similar movies by genre
        ↓
Displays them side by side with posters
```

---

## Project Structure

```
movie_recomendation/
│
├── main.py        ← The entire app
├── setup.bat      ← Run this to install everything and launch the app
├── .env           ← Your TMDB API key (created automatically by setup.bat)
└── README.md      ← This documentation file
```

---

## Limitations & Possible Improvements

| Limitation | Possible Fix |
|---|---|
| Only fetches popular movies | Add search by any movie title using TMDB search API |
| Only uses genre for matching | Add cast, director, and description for better results |
| No ratings shown | Fetch `vote_average` from TMDB and display it |
| 100 movie limit | Increase pages fetched or add pagination |

---

## Key Concepts Glossary

| Term | Plain English Meaning |
|---|---|
| API | A way for two apps to talk to each other over the internet |
| API Key | A secret password that lets your app use another service |
| .env file | A hidden file that stores secret values like API keys |
| DataFrame | A table of data with rows and columns, like a spreadsheet |
| CountVectorizer | Converts words into numbers a computer can compare |
| Cosine Similarity | A score (0–1) measuring how alike two things are |
| Cache | Saved results so the app doesn't repeat the same work |
| Streamlit | A tool to build web apps using only Python |
