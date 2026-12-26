import random
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class RecipeRecommender:
    """Content-based recommender with random discovery cold-start."""

    def __init__(self, recipes: list[dict]):
        self.recipes = recipes
        self.id_to_idx = {r["id"]: i for i, r in enumerate(recipes)}
        self.corpus = [self._build_feature_text(r) for r in recipes]
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=4000)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.corpus)

    @staticmethod
    def _build_feature_text(recipe: dict) -> str:
        """Combine weighted recipe attributes into a single feature string."""
        cuisines = " ".join(recipe.get("cuisines", []))
        ingredients = " ".join(recipe.get("ingredient_tags", []))
        dish_types = " ".join(recipe.get("dish_types", []))
        techniques = " ".join(recipe.get("techniques", []))
        dietary = " ".join(recipe.get("dietary", []))
        skill = recipe.get("skill_level", "")
        title = recipe.get("title", "")
        # Repeat cuisines and dish_types to give them stronger signal
        return f"{cuisines} {cuisines} {dish_types} {dish_types} {ingredients} {techniques} {dietary} {skill} {title}"

    def recommend(self, cooked_ids: list[int], limit: int = 8) -> dict:
        """Return random discovery picks if no history, else content-based picks."""
        valid_cooked = [cid for cid in cooked_ids if cid in self.id_to_idx]

        if not valid_cooked:
            return self._cold_start_random(limit)

        cooked_indices = [self.id_to_idx[cid] for cid in valid_cooked]
        cooked_set = set(cooked_indices)

        # Average TF-IDF vectors of cooked recipes (weight recent ones slightly higher)
        weights = np.linspace(1.0, 1.5, num=len(cooked_indices))
        user_vec = np.zeros((1, self.tfidf_matrix.shape[1]), dtype=np.float64)
        for w, idx in zip(weights, cooked_indices):
            user_vec += w * self.tfidf_matrix[idx].toarray()
        user_vec /= weights.sum()

        sims = cosine_similarity(user_vec, self.tfidf_matrix).flatten()

        # Also compute per-cooked-recipe similarities to explain "Because you made X"
        cooked_matrix = self.tfidf_matrix[cooked_indices]
        per_cooked_sims = cosine_similarity(cooked_matrix, self.tfidf_matrix)

        candidate_indices = [i for i in range(len(self.recipes)) if i not in cooked_set]
        candidate_indices.sort(key=lambda i: sims[i], reverse=True)

        results = []
        for idx in candidate_indices[:limit]:
            best_cooked_pos = int(np.argmax(per_cooked_sims[:, idx]))
            source_recipe = self.recipes[cooked_indices[best_cooked_pos]]
            rec = dict(self.recipes[idx])
            rec["recommend_reason"] = f"Because you made {source_recipe['title']}"
            rec["match_score"] = round(float(sims[idx]) * 100)
            results.append(rec)

        return {
            "mode": "personalized",
            "subtitle": f"Tailored from your {len(valid_cooked)} completed recipe{'s' if len(valid_cooked) != 1 else ''}",
            "recipes": results,
        }

    def _cold_start_random(self, limit: int) -> dict:
        """Randomly sample diverse, beginner-friendly recipes for first-time visitors."""
        beginner_pool = [
            r for r in self.recipes if r.get("skill_level") in ("Absolute Beginner", "Easy")
        ]
        pool = beginner_pool if len(beginner_pool) >= limit else self.recipes
        picks = random.sample(pool, min(limit, len(pool)))

        results = []
        for r in picks:
            rec = dict(r)
            cuisine = r["cuisines"][0] if r.get("cuisines") else "Global"
            rec["recommend_reason"] = f"Random {cuisine} pick"
            results.append(rec)

        return {
            "mode": "discovery",
            "subtitle": "Random beginner-friendly picks — cook any recipe to personalize your feed!",
            "recipes": results,
        }
