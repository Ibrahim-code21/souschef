import json
import random
from collections import Counter
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

from ai_chef import AIChef
from db import SousChefDB
from nutrition import NUTRITION_VERSION, calculate_recipe_calories
from recommender import RecipeRecommender

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "recipes_clean.json"
IMAGES_DIR = BASE_DIR / "recipe_images"

app = Flask(__name__)
db = SousChefDB()

with open(DATA_FILE, "r", encoding="utf-8") as f:
    RECIPES = json.load(f)

for _r in RECIPES:
    if _r.get("nutrition_version") != NUTRITION_VERSION:
        _cal = calculate_recipe_calories(_r)
        _r["nutrition_version"] = _cal["nutrition_version"]
        _r["total_calories"] = _cal["total_calories"]
        _r["per_serving_calories"] = _cal["per_serving_calories"]
        _r["servings_num"] = _cal["servings"]
        _r["total_protein_g"] = _cal["total_protein_g"]
        _r["total_carbs_g"] = _cal["total_carbs_g"]
        _r["total_fat_g"] = _cal["total_fat_g"]
        _r["per_serving_protein_g"] = _cal["per_serving_protein_g"]
        _r["per_serving_carbs_g"] = _cal["per_serving_carbs_g"]
        _r["per_serving_fat_g"] = _cal["per_serving_fat_g"]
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
        "total_protein_g": r.get("total_protein_g", 0.0),
        "total_carbs_g": r.get("total_carbs_g", 0.0),
        "total_fat_g": r.get("total_fat_g", 0.0),
        "per_serving_protein_g": r.get("per_serving_protein_g", 0.0),
        "per_serving_carbs_g": r.get("per_serving_carbs_g", 0.0),
        "per_serving_fat_g": r.get("per_serving_fat_g", 0.0),
    }
    for r in RECIPES
]


def _get_request_user_id() -> str:
    uid = request.headers.get("X-User-Id") or request.args.get("user_id")
    if not uid and request.is_json:
        body = request.get_json(silent=True) or {}
        uid = body.get("user_id")
    return (str(uid or "default").strip() or "default")[:64]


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
    max_calories = request.args.get("max_calories", type=int)
    min_protein = request.args.get("min_protein", type=float)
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

    if max_calories and max_calories > 0:
        filtered = [r for r in filtered if r.get("per_serving_calories", 99999) <= max_calories]

    if min_protein and min_protein > 0:
        filtered = [r for r in filtered if r.get("per_serving_protein_g", 0.0) >= min_protein]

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
        reaction_counts = db.get_recipe_reaction_counts()
        rating_stats = db.get_all_rating_stats()

        def _pop_key(r):
            rc = reaction_counts.get(r["id"], {})
            rs = rating_stats.get(r["id"], {})
            community_boost = (rc.get("likes", 0) - rc.get("dislikes", 0)) * 25 + rs.get("count", 0) * rs.get("average", 0) * 10
            return r.get("rating", 0) * min(r.get("rating_count", 0) + 1, 50) + community_boost

        filtered = sorted(filtered, key=_pop_key, reverse=True)
    elif sort_by == "quickest":
        filtered = sorted(filtered, key=lambda r: r.get("cooking_time", 999))
    elif sort_by == "easiest":
        order = {"Absolute Beginner": 0, "Easy": 1, "Intermediate": 2}
        filtered = sorted(
            filtered,
            key=lambda r: (order.get(r.get("skill_level"), 3), r.get("cooking_time", 999)),
        )
    elif sort_by == "lowest_cal":
        filtered = sorted(filtered, key=lambda r: r.get("per_serving_calories", 99999))
    elif sort_by == "highest_protein":
        filtered = sorted(filtered, key=lambda r: r.get("per_serving_protein_g", 0.0), reverse=True)
    elif sort_by == "top_rated":
        rating_stats = db.get_all_rating_stats()

        def _rate_key(r):
            rs = rating_stats.get(r["id"])
            if rs and rs["count"] > 0:
                return (rs["average"], rs["count"])
            return (r.get("rating", 0), r.get("rating_count", 0))

        filtered = sorted(filtered, key=_rate_key, reverse=True)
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
    uid = _get_request_user_id()
    enriched = dict(recipe)
    enriched["community_rating"] = db.get_recipe_rating_stats(recipe_id, uid)
    enriched["personal_note"] = db.get_note(uid, recipe_id)
    return jsonify(enriched)


@app.route("/api/recommend", methods=["POST"])
def recommend_recipes():
    body = request.get_json(silent=True) or {}
    cooked_ids = body.get("cooked_ids") or []
    limit = min(16, max(1, int(body.get("limit") or 8)))
    return jsonify(recommender.recommend(cooked_ids, limit=limit))


@app.route("/api/recipes/<int:recipe_id>/comments", methods=["GET", "POST"])
def recipe_comments(recipe_id):
    if recipe_id not in RECIPE_BY_ID:
        return jsonify({"error": "Recipe not found"}), 404

    if request.method == "GET":
        return jsonify({"comments": db.get_comments(recipe_id)})

    body = request.get_json(silent=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Comment text is required"}), 400
    author = (body.get("author") or "").strip() or "Home Cook"

    comment = db.add_comment(recipe_id, author, text)
    return jsonify({"comment": comment, "comments": db.get_comments(recipe_id)}), 201


@app.route("/api/recipes/<int:recipe_id>/reaction", methods=["POST"])
def recipe_reaction(recipe_id):
    if recipe_id not in RECIPE_BY_ID:
        return jsonify({"error": "Recipe not found"}), 404
    body = request.get_json(silent=True) or {}
    uid = _get_request_user_id()
    reaction = body.get("reaction")
    if reaction not in (None, "", "like", "not_interested"):
        return jsonify({"error": "Invalid reaction"}), 400
    saved_val = db.set_reaction(uid, recipe_id, reaction or None)
    return jsonify({"recipe_id": recipe_id, "reaction": saved_val})


@app.route("/api/recipes/<int:recipe_id>/rating", methods=["GET", "POST"])
def recipe_rating(recipe_id):
    if recipe_id not in RECIPE_BY_ID:
        return jsonify({"error": "Recipe not found"}), 404
    uid = _get_request_user_id()
    if request.method == "GET":
        return jsonify(db.get_recipe_rating_stats(recipe_id, uid))
    body = request.get_json(silent=True) or {}
    try:
        stars = int(body.get("stars"))
    except (TypeError, ValueError):
        return jsonify({"error": "Stars must be an integer between 1 and 5"}), 400
    if stars < 1 or stars > 5:
        return jsonify({"error": "Stars must be between 1 and 5"}), 400
    stats = db.set_rating(uid, recipe_id, stars)
    return jsonify(stats)


@app.route("/api/recipes/<int:recipe_id>/note", methods=["GET", "PUT"])
def recipe_note(recipe_id):
    if recipe_id not in RECIPE_BY_ID:
        return jsonify({"error": "Recipe not found"}), 404
    uid = _get_request_user_id()
    if request.method == "GET":
        return jsonify(db.get_note(uid, recipe_id))
    body = request.get_json(silent=True) or {}
    note_text = body.get("note_text") or ""
    return jsonify(db.save_note(uid, recipe_id, note_text))


@app.route("/api/recipes/<int:recipe_id>/remix", methods=["POST"])
def remix_recipe_route(recipe_id):
    recipe = RECIPE_BY_ID.get(recipe_id)
    if not recipe:
        return jsonify({"error": "Recipe not found"}), 404
    body = request.get_json(silent=True) or {}
    remix_type = (body.get("remix_type") or "").strip().lower()
    try:
        remixed = ai_chef.remix_recipe(recipe, remix_type)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(remixed)


@app.route("/api/fridge-match", methods=["POST"])
def fridge_match():
    body = request.get_json(silent=True) or {}
    ingredients = body.get("ingredients") or []
    if not isinstance(ingredients, list) or not [x for x in ingredients if str(x).strip()]:
        return jsonify({"error": "Please provide at least one ingredient"}), 400
    limit = min(48, max(1, int(body.get("limit") or 24)))
    matches = ai_chef.match_fridge_ingredients(ingredients, limit=limit)
    return jsonify({"total": len(matches), "recipes": matches})


@app.route("/api/meal-plan", methods=["GET", "POST"])
def meal_plan_route():
    uid = _get_request_user_id()
    if request.method == "GET":
        latest = db.get_latest_meal_plan(uid)
        return jsonify({"plan": latest})
    body = request.get_json(silent=True) or {}
    days = int(body.get("days") or 5)
    target_calories = int(body.get("target_calories") or 2000)
    dietary = (body.get("dietary") or "All").strip()
    cuisines = body.get("cuisines") or []
    name = (body.get("name") or f"{days}-Day Plan ({target_calories} kcal)").strip()[:80]
    plan_data = ai_chef.generate_meal_plan(
        days=days,
        target_calories=target_calories,
        cuisines=cuisines,
        dietary=dietary,
    )
    saved = db.save_meal_plan(uid, name, days, target_calories, dietary, plan_data)
    return jsonify({"plan": saved}), 201


@app.route("/api/collections", methods=["GET", "POST", "DELETE"])
def collections_route():
    uid = _get_request_user_id()
    if request.method == "GET":
        return jsonify({"collections": db.get_collections(uid)})
    if request.method == "DELETE":
        col_id = (request.args.get("id") or "").strip()
        if not col_id:
            return jsonify({"error": "Collection id required"}), 400
        db.delete_collection(uid, col_id)
        return jsonify({"collections": db.get_collections(uid)})
    body = request.get_json(silent=True) or {}
    try:
        col = db.create_collection(uid, body.get("name") or "")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"collection": col, "collections": db.get_collections(uid)}), 201


@app.route("/api/saved", methods=["GET", "POST", "PATCH", "DELETE"])
def saved_route():
    uid = _get_request_user_id()
    if request.method == "GET":
        return jsonify({"items": db.get_saved_items(uid)})
    if request.method == "DELETE":
        key = (request.args.get("key") or "").strip()
        if key:
            db.remove_saved_item(uid, key)
        else:
            db.clear_saved_items(uid)
        return jsonify({"items": db.get_saved_items(uid)})
    body = request.get_json(silent=True) or {}
    if request.method == "PATCH":
        key = (body.get("recipe_key") or "").strip()
        col_id = body.get("collection_id")
        if not key:
            return jsonify({"error": "recipe_key required"}), 400
        db.move_saved_item(uid, key, col_id)
        return jsonify({"items": db.get_saved_items(uid)})

    dish = body.get("dish")
    key = (body.get("recipe_key") or "").strip()
    if not isinstance(dish, dict) or not key:
        return jsonify({"error": "dish and recipe_key required"}), 400
    recipe_id = dish.get("id") if isinstance(dish.get("id"), int) else None
    col_id = body.get("collection_id")
    db.upsert_saved_item(uid, key, recipe_id, col_id, dish)
    return jsonify({"items": db.get_saved_items(uid)}), 201


@app.route("/api/shopping-list", methods=["GET", "POST", "PATCH", "DELETE"])
def shopping_list_route():
    uid = _get_request_user_id()
    if request.method == "GET":
        return jsonify({"items": db.get_shopping_list(uid)})
    if request.method == "DELETE":
        item_id = (request.args.get("id") or "").strip()
        if item_id:
            db.delete_shopping_item(uid, item_id)
        else:
            checked_only = (request.args.get("checked") or "").strip().lower() in ("1", "true", "yes")
            db.clear_shopping_list(uid, checked_only=checked_only)
        return jsonify({"items": db.get_shopping_list(uid)})
    body = request.get_json(silent=True) or {}
    if request.method == "PATCH":
        item_id = (body.get("id") or "").strip()
        checked = bool(body.get("checked"))
        if not item_id:
            return jsonify({"error": "id required"}), 400
        db.toggle_shopping_item(uid, item_id, checked)
        return jsonify({"items": db.get_shopping_list(uid)})

    raw_items = body.get("items") or []
    normalized = []
    for entry in raw_items:
        if isinstance(entry, str) and entry.strip():
            normalized.append(
                {
                    "item_text": entry.strip(),
                    "aisle": ai_chef.classify_aisle(entry),
                    "recipe_title": str(body.get("recipe_title") or ""),
                }
            )
        elif isinstance(entry, dict) and (entry.get("item_text") or "").strip():
            txt = entry["item_text"].strip()
            normalized.append(
                {
                    "item_text": txt,
                    "aisle": entry.get("aisle") or ai_chef.classify_aisle(txt),
                    "recipe_title": str(entry.get("recipe_title") or body.get("recipe_title") or ""),
                }
            )
    items = db.add_shopping_items(uid, normalized)
    return jsonify({"items": items}), 201


@app.route("/api/ai-chef", methods=["POST"])
def ask_ai_chef():
    body = request.get_json(silent=True) or {}
    message = body.get("message") or ""
    mode = body.get("mode") or "auto"
    context = body.get("context") or None
    history = body.get("history") or None
    return jsonify(ai_chef.respond(message, mode=mode, context=context, history=history))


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
