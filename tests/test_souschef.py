import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import nutrition
from db import SousChefDB
from ai_chef import AIChef
from recommender import RecipeRecommender
import app as flask_app_module


class TestNutrition(unittest.TestCase):
    def test_standard_and_pakistani_ingredients(self):
        chicken = nutrition.calculate_ingredient_calories("200g chicken breast")
        self.assertGreater(chicken["calories"], 100)
        self.assertGreater(chicken["protein_g"], 20)

        ghee = nutrition.calculate_ingredient_calories("2 tablespoons ghee")
        self.assertGreater(ghee["calories"], 150)
        self.assertGreater(ghee["fat_g"], 15)

        dal = nutrition.calculate_ingredient_calories("1 cup chana dal")
        self.assertGreater(dal["calories"], 200)
        self.assertGreater(dal["protein_g"], 10)
        self.assertGreater(dal["carbs_g"], 20)

        mutton = nutrition.calculate_ingredient_calories("500g mutton shoulder")
        self.assertGreater(mutton["calories"], 400)
        self.assertGreater(mutton["protein_g"], 30)

    def test_empty_and_recipe_totals(self):
        empty = nutrition.calculate_ingredient_calories("")
        self.assertEqual(empty["calories"], 0)
        self.assertEqual(empty["protein_g"], 0)

        summary = nutrition.calculate_recipe_calories(
            {
                "ingredients": ["2 tablespoons olive oil", "1 cup basmati rice", "200g chicken breast"],
                "servings_num": 4,
            }
        )
        self.assertGreater(summary["total_calories"], 500)
        self.assertEqual(
            summary["per_serving_calories"],
            round(summary["total_calories"] / 4),
        )
        self.assertIn("per_serving_protein_g", summary)
        self.assertIn("per_serving_carbs_g", summary)
        self.assertIn("per_serving_fat_g", summary)


class TestSousChefDB(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test_souschef.db")
        self.db = SousChefDB(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_comments_reactions_ratings_notes(self):
        c = self.db.add_comment(1, "Ali", "Turned out delicious with extra ginger!")
        self.assertEqual(c["author"], "Ali")
        comments = self.db.get_comments(1)
        self.assertEqual(len(comments), 1)

        r = self.db.set_reaction("u1", 1, "like")
        self.assertEqual(r, "like")
        r2 = self.db.set_reaction("u1", 1, None)
        self.assertIsNone(r2)

        self.db.set_rating("u1", 1, 5)
        stats = self.db.set_rating("u2", 1, 3)
        self.assertEqual(stats["count"], 2)
        self.assertEqual(stats["average"], 4.0)
        self.assertEqual(stats["user_stars"], 3)

        note = self.db.save_note("u1", 1, "Reduced salt by half")
        self.assertEqual(note["note_text"], "Reduced salt by half")
        self.assertEqual(self.db.get_note("u1", 1)["note_text"], "Reduced salt by half")

    def test_collections_saved_meal_plan_and_shopping(self):
        cols = self.db.get_collections("u1")
        self.assertGreaterEqual(len(cols), 3)
        custom = self.db.create_collection("u1", "Sunday Feasts")
        self.assertEqual(custom["name"], "Sunday Feasts")

        self.db.upsert_saved_item("u1", "id_10", 10, cols[0]["id"], {"id": 10, "title": "Chicken Karahi"})
        items = self.db.get_saved_items("u1")
        self.assertEqual(len(items), 1)
        self.db.move_saved_item("u1", "id_10", custom["id"])
        moved = self.db.get_saved_items("u1")
        self.assertEqual(moved[0]["collection_id"], custom["id"])
        self.db.remove_saved_item("u1", "id_10")
        self.assertEqual(len(self.db.get_saved_items("u1")), 0)

        plan = self.db.save_meal_plan("u1", "Week 1", 3, 2000, "Vegetarian", {"days_list": [{"day": 1}]})
        self.assertEqual(plan["days"], 3)
        latest = self.db.get_latest_meal_plan("u1")
        self.assertEqual(latest["name"], "Week 1")

        self.db.add_shopping_items("u1", [{"item_text": "2 tomatoes", "aisle": "Produce", "recipe_title": "Karahi"}])
        shop = self.db.get_shopping_list("u1")
        self.assertEqual(len(shop), 1)
        self.db.toggle_shopping_item("u1", shop[0]["id"], True)
        self.assertTrue(self.db.get_shopping_list("u1")[0]["checked"])
        self.db.clear_shopping_list("u1", checked_only=True)
        self.assertEqual(len(self.db.get_shopping_list("u1")), 0)


class TestAIChefAndRecommender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample_recipes = [
            {
                "id": 0,
                "title": "Lahori Chicken Karahi",
                "cuisines": ["Pakistani"],
                "skill_level": "Easy",
                "cooking_time": 40,
                "servings_num": 4,
                "dietary": ["Gluten-Free", "Dairy-Free"],
                "ingredients": [
                    "750g chicken, bone-in pieces",
                    "4 large tomatoes, chopped",
                    "3 tablespoons ghee or oil",
                    "1 tablespoon ginger-garlic paste",
                    "1 teaspoon crushed red chili",
                ],
                "ingredient_tags": ["chicken", "tomatoes", "ghee", "garlic", "ginger"],
                "dish_types": ["Main Course"],
                "techniques": ["simmer", "saute"],
                "steps": [
                    {"step_number": 1, "text": "Heat ghee and sear chicken over high heat.", "duration_seconds": 360},
                    {"step_number": 2, "text": "Simmer with tomatoes and ginger-garlic until thick.", "duration_seconds": 900},
                ],
                "per_serving_calories": 420,
                "per_serving_protein_g": 36.0,
                "per_serving_carbs_g": 8.0,
                "per_serving_fat_g": 26.0,
                "image_url": "/recipe_images/0.jpg",
            },
            {
                "id": 1,
                "title": "Creamy Spinach Dal",
                "cuisines": ["Pakistani", "South Asian"],
                "skill_level": "Easy",
                "cooking_time": 25,
                "servings_num": 4,
                "dietary": ["Vegetarian", "Gluten-Free"],
                "ingredients": [
                    "1 cup chana dal",
                    "2 cups spinach",
                    "1 tablespoon butter",
                    "1 onion",
                    "2 cloves garlic",
                ],
                "ingredient_tags": ["dal", "spinach", "butter", "onion", "garlic"],
                "dish_types": ["Main Course"],
                "techniques": ["simmer"],
                "steps": [
                    {"step_number": 1, "text": "Boil dal until tender.", "duration_seconds": 900},
                    {"step_number": 2, "text": "Fold in butter and garlic tempering.", "duration_seconds": 180},
                ],
                "per_serving_calories": 310,
                "per_serving_protein_g": 16.0,
                "per_serving_carbs_g": 38.0,
                "per_serving_fat_g": 9.0,
                "image_url": "/recipe_images/1.jpg",
            },
        ]
        cls.chef = AIChef(cls.sample_recipes)

    def test_context_and_non_replaceable_guard(self):
        ctx = {
            "recipe_title": "Lahori Chicken Karahi",
            "ingredients": self.sample_recipes[0]["ingredients"],
            "current_step_text": "Simmer with tomatoes and ginger-garlic until thick.",
        }
        res = self.chef.respond("explain this step", mode="auto", context=ctx, history=[{"role": "user", "content": "hi"}])
        self.assertIn("Lahori Chicken Karahi", res["reply"])

        saffron_res = self.chef.respond("substitute for saffron", mode="auto", context=ctx)
        self.assertIn("saffron", saffron_res["reply"].lower())

    def test_remix_fridge_and_meal_plan(self):
        for mode in ("vegetarian", "dairy_free", "high_protein", "quick_25", "spicier"):
            remixed = self.chef.remix_recipe(self.sample_recipes[0], mode)
            self.assertTrue(remixed["is_remixed"])
            self.assertIn("total_calories", remixed)
            self.assertGreater(len(remixed["ingredients"]), 0)

        fridge = self.chef.match_fridge_ingredients(["chicken", "tomato", "garlic", "ginger"], limit=5)
        self.assertEqual(fridge[0]["id"], 0)
        self.assertGreaterEqual(fridge[0]["match_percent"], 50)

        plan = self.chef.generate_meal_plan(days=3, target_calories=1800)
        self.assertEqual(len(plan["days_list"]), 3)
        self.assertGreater(len(plan["shopping_items"]), 0)

    def test_recommender(self):
        rec = RecipeRecommender(self.sample_recipes)
        cold = rec.recommend([], limit=2)
        self.assertEqual(cold["mode"], "discovery")
        warm = rec.recommend([0], limit=1)
        self.assertEqual(warm["mode"], "personalized")
        self.assertEqual(warm["recipes"][0]["id"], 1)


class TestFlaskAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.orig_db = flask_app_module.db
        flask_app_module.db = SousChefDB(os.path.join(cls.tmp.name, "api_test.db"))
        flask_app_module.app.config["TESTING"] = True
        cls.client = flask_app_module.app.test_client()

    @classmethod
    def tearDownClass(cls):
        flask_app_module.db = cls.orig_db
        cls.tmp.cleanup()

    def test_home_and_meta_and_pakistani(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        html = home.data.decode("utf-8")
        self.assertIn("theme.css", html)
        self.assertIn("fridgeModal", html)

        meta = self.client.get("/api/meta").get_json()
        self.assertGreaterEqual(meta["total_recipes"], 1400)
        pk = [c for c in meta["cuisines"] if c["name"] == "Pakistani"]
        self.assertEqual(len(pk), 1)
        self.assertGreaterEqual(pk[0]["count"], 35)

    def test_recipes_filters_and_sorts(self):
        pk_res = self.client.get("/api/recipes?cuisine=Pakistani&limit=50").get_json()
        self.assertGreaterEqual(pk_res["total"], 35)

        for sort_mode in ("popular", "quickest", "easiest", "lowest_cal", "highest_protein", "top_rated"):
            res = self.client.get(f"/api/recipes?sort={sort_mode}&limit=5")
            self.assertEqual(res.status_code, 200)

        veg = self.client.get("/api/recipes?dietary=Vegetarian&max_calories=600&limit=5").get_json()
        for r in veg["recipes"]:
            self.assertLessEqual(r["per_serving_calories"], 600)

    def test_recipe_detail_social_remix_and_tools(self):
        headers = {"X-User-Id": "test_user_1"}
        detail = self.client.get("/api/recipes/0", headers=headers).get_json()
        self.assertIn("per_serving_protein_g", detail)
        self.assertIn("community_rating", detail)
        self.assertIn("personal_note", detail)

        # Reaction, Rating, Note, Comment, Remix
        react = self.client.post("/api/recipes/0/reaction", json={"reaction": "like"}, headers=headers)
        self.assertEqual(react.status_code, 200)

        rate = self.client.post("/api/recipes/0/rating", json={"stars": 5}, headers=headers).get_json()
        self.assertEqual(rate["average"], 5.0)

        note = self.client.put("/api/recipes/0/note", json={"note_text": "Extra lemon!"}, headers=headers).get_json()
        self.assertEqual(note["note_text"], "Extra lemon!")

        cmt_res = self.client.post("/api/recipes/0/comments", json={"author": "Tester", "text": "Great dish!"})
        self.assertEqual(cmt_res.status_code, 201)
        cmt = cmt_res.get_json()["comment"]
        self.assertEqual(cmt["author"], "Tester")

        remix = self.client.post("/api/recipes/0/remix", json={"remix_type": "higher_protein"}).get_json()
        self.assertTrue(remix["is_remixed"])

        # Fridge, Meal Plan, Collections, Saved, Shopping List, AI Chef
        fridge = self.client.post("/api/fridge-match", json={"ingredients": ["chicken", "tomato", "onion"], "limit": 5}).get_json()
        self.assertGreater(len(fridge["recipes"]), 0)

        plan = self.client.post("/api/meal-plan", json={"days": 3, "target_calories": 2000}, headers=headers).get_json()
        self.assertEqual(len(plan["plan"]["days_list"]), 3)

        cols = self.client.get("/api/collections", headers=headers).get_json()["collections"]
        self.assertGreaterEqual(len(cols), 3)

        saved = self.client.post("/api/saved", json={"recipe_key": "id_0", "dish": detail, "collection_id": cols[0]["id"]}, headers=headers)
        self.assertIn(saved.status_code, (200, 201))

        shop = self.client.post("/api/shopping-list", json={"items": ["2 onions", "500g chicken"], "recipe_title": detail["title"]}, headers=headers).get_json()
        self.assertGreaterEqual(len(shop["items"]), 2)

        ai = self.client.post(
            "/api/ai-chef",
            json={"message": "too salty", "history": [{"role": "user", "content": "hi"}], "context": {"recipe_title": detail["title"]}},
        ).get_json()
        self.assertIn("reply", ai)


if __name__ == "__main__":
    unittest.main()
