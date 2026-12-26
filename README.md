<div align="center">

<img src="static/img/favicon.svg" alt="SousChef" width="56" height="56" />

# SousChef

**An illustrated, stove-ready cooking studio built with Flask and vanilla JS.**

1,372 recipes · USDA-backed calorie breakdowns · Client-side collaborative filtering · Guided step timers · Built-in kitchen assistant

[![Python](https://img.shields.io/badge/Python-3.15-3776AB?style=flat-square&logo=python&logoColor=white)](#setup)
[![Flask](https://img.shields.io/badge/Flask-3.1-25251F?style=flat-square&logo=flask&logoColor=white)](#architecture)
[![Vanilla JS](https://img.shields.io/badge/Frontend-Vanilla%20JS%20%26%20CSS-A83D2B?style=flat-square)](#architecture)
[![WCAG 2.2 AA](https://img.shields.io/badge/Accessibility-WCAG%202.2%20AA-1E6B43?style=flat-square)](#accessibility)

</div>

---

Most recipe sites bury the actual cooking instructions under life stories and pop-ups. **SousChef** treats recipe discovery like flipping through a working cookbook—warm paper surfaces, food photography up front, and a quiet cooking mode with built-in timers once you step up to the stove.

Everything runs locally on Flask and vanilla HTML/CSS/JS with zero frontend build tools or external font dependencies.

---

## What It Does

### Discovery & Browsing
- **Asymmetric Feature Spread**: A 40/60 paper-and-photo spotlight with directional photo wipes, fluid serif titles, per-serving calories, and stationary Prev/Next controls.
- **Personalized Shelves**: Horizontal scroll-snap rows (*Recommended for You*, *Because you liked/saved/cooked…*, *Most Popular*, *Quick Meals*, *Beginner Friendly*, *Continue Browsing*, and *New to Explore*).
- **Cuisine Index**: Collapsible left sidebar (drawer on mobile) with 33 major cuisines, local SVG flags, and an automatic **Other Cuisines** group for the 57 smaller regional cuisines (< 15 recipes). Synced with `?cuisine=` in the URL for browser Back/Forward navigation.
- **Live Search & Filters**: Keyboard-navigable search dropdown (`/` shortcut) plus skill-level, duration, and sort filters with removable active-filter pills.

### Recipe Details & Nutrition
- **Two-Column Cookbook Spread**: Ingredients on the left, numbered method steps on the right (with sticky *Ingredients / Method* jump buttons on mobile).
- **USDA-Referenced Calorie Engine** (`nutrition.py`): Parses mixed fractions, Unicode fractions (`½`, `¼`), ranges, compound quantities (`1/4 cup plus 2 teaspoons`), and parenthetical package weights (`1 (10- to 12-ounce) bunch`) to compute per-ingredient grams/kcal, total dish calories, and per-serving calories across all 1,372 recipes.
- **Like, Dislike, Save & Comments**: Reactions sync instantly across every card copy on the page without layout shifts, and each dish includes a persistent comment section (`data/comments.json`).

### At the Stove (Cooking Mode)
- **Elapsed & Step Countdown Timers**: Tabular numerals so clocks never jitter, progress bar, Start/Pause/Reset controls, and a Web Audio completion chime.
- **Culinary Jargon Tooltips**: Hover or keyboard-focus highlighted terms (*sauté, simmer, al dente, deglaze, fold, blanch, braise*, etc.) for quick definitions.
- **Inline Help Without Leaving Your Step**: Click **Simplify Step** to break a dense instruction into numbered mini-steps inline, or **AI Swap** next to any ingredient to get pantry replacements—all while your timers keep running.

### SousChef AI Assistant
- **Kitchen Mishap Rescue**: Practical fixes for 15+ common problems (oversalted, too spicy, watery, burnt bottom, curdled sauce, bland, lumpy, etc.).
- **Honest Ingredient Substitutions**: ~40 pantry swaps plus explicit warnings when an ingredient cannot be swapped cleanly (e.g., saffron, yeast, gelatin, or the namesake ingredient of a dish).
- **Photo / Video Pantry Scanner**: Upload a fridge photo or short clip to extract ingredients (uses `gemini-2.5-flash` when `GEMINI_API_KEY` is set, or an offline OpenCV HSV/edge fallback), tweak portions, and generate 4 custom cuisine dishes alongside catalog matches.

---

## How Recommendations Work

SousChef runs two complementary recommenders:

1. **Client-Side Collaborative Filtering** (`static/js/recommender.js`):
   - Tracks implicit and explicit interactions in `localStorage`: `view (+1)`, `save (+3)`, `cooked (+4)`, `like (+5)`, and `not_interested (-3)`.
   - Blends `user × recipe` cosine similarity (seeded with demo profiles for cold start, `65%` weight) with content similarity over cuisines, dish types, ingredient tags, and techniques (`35%` weight).
   - Attaches plain-language explanations to every pick (e.g., *"Because you liked…"*).
2. **Server-Side Content Similarity** (`recommender.py`):
   - Uses `scikit-learn`'s `TfidfVectorizer` and cosine similarity over weighted recipe attributes for `/api/recommend`.

---

## Accessibility

Built around WCAG 2.2 AA practices:
- **Keyboard Navigation**: Skip-to-content link, `/` to focus search, `ArrowLeft`/`ArrowRight` in carousels, `Esc` to close modals/drawers, and full focus trapping with focus restoration.
- **Settings Modal**: Text size presets (`A` / `A+` / `A++`), High Contrast mode, Dark/Light theme toggle, Dyslexia-friendly spacing, and Reduce Motion (also honors `prefers-reduced-motion`).
- **Touch Targets & Announcements**: 44×44 CSS-pixel minimum hit areas on interactive controls and `aria-live="polite"` status updates.

---

## Architecture

```text
├── app.py                   # Flask server, startup calorie enrichment, REST endpoints
├── ai_chef.py               # Rule-based + Gemini Vision/chat kitchen assistant
├── nutrition.py             # USDA FoodData Central ingredient parser & calorie engine
├── recommender.py           # Server-side TF-IDF recommender
├── prepare_data.py          # Dataset cleaner (recipes_images.json -> data/recipes_clean.json)
├── requirements.txt         # Python dependencies
├── data/
│   └── recipes_clean.json   # 1,372 cleaned recipes with local images & step durations
├── recipe_images/           # Local .jpg dish photography (1,372 images)
├── templates/
│   └── index.html           # Semantic HTML shell, sidebar, discovery & modal templates
└── static/
    ├── css/style.css        # Design tokens, dark/light/high-contrast themes, cookbook layout
    ├── img/                 # Favicon, SousChef AI mascot, and 16 local SVG country flags
    └── js/
        ├── recommender.js   # Client-side collaborative filtering & reaction toggles
        └── app.js           # UI state, search, filters, timers, inline AI, comments, a11y
```

---

## Setup

### 1. Clone and create a virtual environment

```powershell
git clone https://github.com/Ibrahim-code21/souschef-cookbook.git
cd souschef-cookbook
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. *(Optional)* Enable Gemini Vision & AI replies

Without an API key, SousChef AI runs using its built-in culinary rule engine and OpenCV media analyzer. To enable `gemini-2.5-flash`:

```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

### 3. Run the app

```powershell
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the SousChef web app |
| `GET` | `/recipe_images/<filename>` | Serves local dish photography |
| `GET` | `/api/meta` | Recipe count, 33 major cuisines + `Other Cuisines`, dietary tags, and skill counts |
| `GET` | `/api/catalog` | Lightweight summaries + calorie totals for all 1,372 recipes |
| `GET` | `/api/recipes` | Multi-word search, cuisine/skill/dietary/time filters, sort, and pagination |
| `GET` | `/api/recipes/<id>` | Full recipe details, per-ingredient calories, and timed steps |
| `GET` / `POST` | `/api/recipes/<id>/comments` | Read or post persisted recipe comments |
| `POST` | `/api/recommend` | Server-side TF-IDF recommendations |
| `POST` | `/api/ai-chef` | SousChef AI chat (`substitute`, `simplify`, `mishap`, `search`) |
| `POST` | `/api/ai-chef/analyze-media` | Extract ingredients from an uploaded image or video |
| `POST` | `/api/ai-chef/custom-dish` | Generate 4 custom cuisine variants + catalog matches |

---

## Note on Raw Dataset

`data/recipes_clean.json` (1,372 cleaned recipes) and `recipe_images/` are included so the app runs out of the box. The raw 65 MB `recipes_images.json` dump and local runtime `data/comments.json` are excluded via `.gitignore`.
