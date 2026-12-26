import json
import random
import threading
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

from ai_chef import AIChef
from nutrition import calculate_recipe_calories
from recommender import RecipeRecommender

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "recipes_clean.json"
COMMENTS_FILE = BASE_DIR / "data" / "comments.json"
IMAGES_DIR = BASE_DIR / "recipe_images"
_comments_lock = threading.Lock()

app = Flask(__name__)

with open(DATA_FILE, "r", encoding="utf-8") as f:
    RECIPES = json.load(f)

for _r in RECIPES:
    _cal = calculate_recipe_calories(_r)
    _r["total_calories"] = _cal["total_calories"]
    _r["per_serving_calories"] = _cal["per_serving_calories"]
    _r["servings_num"] = _cal["servings"]
    _r["ingredient_calories"] = _cal["ingredient_calories"]

RECIPE_BY_ID = {r["id"]: r for r in RECIPES}
recommender = RecipeRecommender(RECIPES)
ai_chef = AIChef(RECIPES)

# Precompute cuisine counts (prioritize clean country/regional cuisines)
_cuisine_counter = Counter()
_dietary_counter = Counter()
for r in RECIPES:
    for c in r.get("cuisines", []):
        _cuisine_counter[c] += 1
    for d in r.get("dietary", []):
        _dietary_counter[d] += 1

MAJOR_CUISINES = [
    {"name": name, "count": count}
    for name, count in _cuisine_counter.most_common()
    if count >= 15
]
MINOR_CUISINE_NAMES = {
    name for name, count in _cuisine_counter.items() if count < 15
}
_other_cuisine_count = sum(
    1 for r in RECIPES if any(c in MINOR_CUISINE_NAMES for c in r.get("cuisines", []))
)
TOP_CUISINES = list(MAJOR_CUISINES)
if _other_cuisine_count > 0:
    TOP_CUISINES.append({"name": "Other Cuisines", "count": _other_cuisine_count})
TOP_DIETARY = [
    {"name": name, "count": count}
    for name, count in _dietary_counter.most_common(10)
]

CATALOG_SUMMARY = [
    {
        "id": r["id"],
        "title": r.get("title", ""),
        "description": r.get("description", ""),
        "cuisines": r.get("cuisines", []),
        "skill_level": r.get("skill_level", "Easy"),
        "cooking_time": r.get("cooking_time", 30),
        "time_estimated": r.get("time_estimated", False),
        "image_url": r.get("image_url", ""),
        "ingredient_tags": r.get("ingredient_tags", []),
        "dish_types": r.get("dish_types", []),
        "techniques": r.get("techniques", []),
        "dietary": r.get("dietary", []),
        "total_calories": r.get("total_calories", 0),
        "per_serving_calories": r.get("per_serving_calories", 0),
        "servings_num": r.get("servings_num", 4),
    }
    for r in RECIPES
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/recipe_images/<path:filename>")
def serve_image(filename):
    return send_from_directory(IMAGES_DIR, filename)


@app.route("/api/catalog")
def get_catalog():
    return jsonify({"recipes": CATALOG_SUMMARY})


@app.route("/api/meta")
def get_meta():
    skill_counts = Counter(r.get("skill_level") for r in RECIPES)
    return jsonify(
        {
            "total_recipes": len(RECIPES),
            "cuisines": TOP_CUISINES,
            "minor_cuisines": sorted(MINOR_CUISINE_NAMES),
            "dietary": TOP_DIETARY,
            "skills": [
                {"name": "Absolute Beginner", "count": skill_counts.get("Absolute Beginner", 0)},
                {"name": "Easy", "count": skill_counts.get("Easy", 0)},
                {"name": "Intermediate", "count": skill_counts.get("Intermediate", 0)},
            ],
        }
    )


@app.route("/api/recipes")
def list_recipes():
    q = (request.args.get("q") or "").strip().lower()
    cuisine = (request.args.get("cuisine") or "").strip()
    skill = (request.args.get("skill") or "").strip()
    dietary = (request.args.get("dietary") or "").strip()
    max_time = request.args.get("max_time", type=int)
    sort_by = (request.args.get("sort") or "popular").strip()
    page = max(1, request.args.get("page", default=1, type=int))
    limit = min(48, max(1, request.args.get("limit", default=18, type=int)))

    filtered = RECIPES

    if cuisine and cuisine != "All":
        if cuisine == "Other Cuisines":
            filtered = [
                r for r in filtered
                if any(c in MINOR_CUISINE_NAMES for c in r.get("cuisines", []))
            ]
        else:
            filtered = [r for r in filtered if cuisine in r.get("cuisines", [])]

    if skill and skill != "All":
        filtered = [r for r in filtered if r.get("skill_level") == skill]

    if dietary and dietary != "All":
        filtered = [r for r in filtered if dietary in r.get("dietary", [])]

    if max_time and max_time > 0:
        filtered = [r for r in filtered if r.get("cooking_time", 999) <= max_time]

    if q:
        terms = [t for t in q.split() if t]
        def _matches_query(r):
            haystack = " ".join(
                [
                    r.get("title", ""),
                    r.get("description", ""),
                    " ".join(r.get("ingredients", [])),
                    " ".join(r.get("cuisines", [])),
                ]
            ).lower()
            return all(term in haystack for term in terms)

        filtered = [r for r in filtered if _matches_query(r)]

    if sort_by == "popular":
        filtered = sorted(
            filtered,
            key=lambda r: (r.get("rating", 0) * min(r.get("rating_count", 0) + 1, 50)),
            reverse=True,
        )
    elif sort_by == "quickest":
        filtered = sorted(filtered, key=lambda r: r.get("cooking_time", 999))
    elif sort_by == "easiest":
        order = {"Absolute Beginner": 0, "Easy": 1, "Intermediate": 2}
        filtered = sorted(
            filtered,
            key=lambda r: (order.get(r.get("skill_level"), 3), r.get("cooking_time", 999)),
        )
    elif sort_by == "random":
        filtered = list(filtered)
        random.shuffle(filtered)

    total = len(filtered)
    start = (page - 1) * limit
    end = start + limit
    page_items = filtered[start:end]

    return jsonify(
        {
            "total": total,
            "page": page,
            "limit": limit,
            "has_more": end < total,
            "recipes": page_items,
        }
    )


@app.route("/api/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = RECIPE_BY_ID.get(recipe_id)
    if not recipe:
        return jsonify({"error": "Recipe not found"}), 404
    return jsonify(recipe)


@app.route("/api/recommend", methods=["POST"])
def recommend_recipes():
    body = request.get_json(silent=True) or {}
    cooked_ids = body.get("cooked_ids") or []
    limit = min(16, max(1, int(body.get("limit") or 8)))
    return jsonify(recommender.recommend(cooked_ids, limit=limit))


def _load_comments():
    if not COMMENTS_FILE.exists():
        return {}
    try:
        with open(COMMENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_comments(data):
    COMMENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = COMMENTS_FILE.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp_path.replace(COMMENTS_FILE)


@app.route("/api/recipes/<int:recipe_id>/comments", methods=["GET", "POST"])
def recipe_comments(recipe_id):
    if recipe_id not in RECIPE_BY_ID:
        return jsonify({"error": "Recipe not found"}), 404

    key = str(recipe_id)
    if request.method == "GET":
        with _comments_lock:
            all_comments = _load_comments()
            comments = list(reversed(all_comments.get(key, [])))
        return jsonify({"comments": comments})

    body = request.get_json(silent=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Comment text is required"}), 400
    if len(text) > 500:
        text = text[:500]

    author = (body.get("author") or "").strip() or "Home Cook"
    if len(author) > 60:
        author = author[:60]

    comment = {
        "id": uuid.uuid4().hex[:12],
        "author": author,
        "text": text,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    with _comments_lock:
        all_comments = _load_comments()
        recipe_list = all_comments.setdefault(key, [])
        recipe_list.append(comment)
        _save_comments(all_comments)
        comments = list(reversed(recipe_list))

    return jsonify({"comment": comment, "comments": comments}), 201


@app.route("/api/ai-chef", methods=["POST"])
def ask_ai_chef():
    body = request.get_json(silent=True) or {}
    message = body.get("message") or ""
    mode = body.get("mode") or "auto"
    context = body.get("context") or None
    return jsonify(ai_chef.respond(message, mode=mode, context=context))


@app.route("/api/ai-chef/analyze-media", methods=["POST"])
def analyze_media_ingredients():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files["file"]
    data = f.read()
    if not data:
        return jsonify({"error": "Empty file"}), 400
    return jsonify(ai_chef.analyze_media(data, f.filename or "upload.jpg"))


@app.route("/api/ai-chef/custom-dish", methods=["POST"])
def build_custom_dish():
    body = request.get_json(silent=True) or {}
    ingredients = body.get("ingredients") or []
    return jsonify(ai_chef.create_custom_dish(ingredients))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
