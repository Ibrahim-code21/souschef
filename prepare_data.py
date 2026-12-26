import json
import os
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_JSON = BASE_DIR / "recipes_images.json"
IMAGES_DIR = BASE_DIR / "recipe_images"
OUT_DIR = BASE_DIR / "data"
OUT_JSON = OUT_DIR / "recipes_clean.json"

# Regex to extract step durations like "3 to 5 minutes", "12 minutes", "1 hour", "30 seconds"
TIME_PATTERN = re.compile(
    r"(?:(\d+(?:\.\d+)?)\s*(?:to|-|–)\s*)?(\d+(?:\.\d+)?)\s*"
    r"(hours?|hrs?|minutes?|mins?|seconds?|secs?)\b",
    re.IGNORECASE,
)


def parse_step_duration_seconds(text: str) -> int:
    """Extract the primary duration in seconds from a step instruction, or 0 if none."""
    matches = TIME_PATTERN.findall(text)
    if not matches:
        return 0
    total_seconds = 0
    for low_str, high_str, unit in matches:
        high_val = float(high_str)
        if low_str:
            val = (float(low_str) + high_val) / 2.0
        else:
            val = high_val
        u = unit.lower()
        if u.startswith("hour") or u.startswith("hr"):
            total_seconds += int(round(val * 3600))
        elif u.startswith("min"):
            total_seconds += int(round(val * 60))
        elif u.startswith("sec"):
            total_seconds += int(round(val))
    return total_seconds


def compute_skill_level(recipe: dict, steps: list, cooking_time: int) -> str:
    """Classify recipe into Absolute Beginner, Easy, or Intermediate."""
    tags = recipe.get("tags") or {}
    simple = set(tags.get("simple-cooking") or [])
    techniques = set(tags.get("technique") or [])
    num_ingredients = len(recipe.get("ingredients") or [])
    num_steps = len(steps)

    if (
        "No-Cook" in techniques
        or "5 Ingredients or Fewer" in simple
        or (num_ingredients <= 6 and num_steps <= 4 and cooking_time <= 25)
    ):
        return "Absolute Beginner"
    if (
        "Easy" in simple
        or "Quick" in simple
        or "One-Pot Meals" in simple
        or (num_ingredients <= 10 and num_steps <= 6 and cooking_time <= 45)
    ):
        return "Easy"
    return "Intermediate"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    image_map = {
        os.path.splitext(f)[0]: f
        for f in os.listdir(IMAGES_DIR)
        if os.path.isfile(IMAGES_DIR / f)
    }

    with open(RAW_JSON, "r", encoding="utf-8") as f:
        raw_recipes = json.load(f)

    cleaned = []
    idx = 0
    for r in raw_recipes:
        img_key = r.get("image_filename")
        if not img_key or img_key not in image_map:
            continue

        raw_inst = r.get("instructions") or {}
        if isinstance(raw_inst, dict):
            ordered_items = sorted(
                raw_inst.items(),
                key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 999,
            )
            step_texts = [v.strip() for _, v in ordered_items if v and v.strip()]
        elif isinstance(raw_inst, list):
            step_texts = [str(s).strip() for s in raw_inst if s and str(s).strip()]
        else:
            continue

        if not step_texts:
            continue

        steps = []
        parsed_durs = []
        for i, st in enumerate(step_texts, start=1):
            dur = parse_step_duration_seconds(st)
            parsed_durs.append(dur)
            steps.append(
                {
                    "step_number": i,
                    "text": st,
                    "duration_seconds": dur,
                }
            )

        raw_time = int(r.get("cooking_time") or 0)
        time_estimated = False
        if raw_time <= 0:
            time_estimated = True
            est_mins = max(15, round(sum(parsed_durs) / 60) + len(steps) * 3)
            cooking_time = est_mins
        else:
            cooking_time = raw_time

        # Distribute total cooking_time * 60 across all steps so every step has a timer
        total_target_sec = cooking_time * 60
        explicit_sum = sum(parsed_durs)
        zero_indices = [i for i, d in enumerate(parsed_durs) if d == 0]

        if explicit_sum == 0:
            # Divide total time evenly across all steps
            per_step = max(60, total_target_sec // len(steps))
            for i, s in enumerate(steps):
                s["duration_seconds"] = per_step
            # Adjust last step for exact rounding
            diff = total_target_sec - sum(s["duration_seconds"] for s in steps)
            if diff > 0:
                steps[-1]["duration_seconds"] += diff
        elif not zero_indices:
            # All steps have explicit times; scale proportionally to match total_target_sec
            scale = total_target_sec / explicit_sum
            for s in steps:
                s["duration_seconds"] = max(30, int(round(s["duration_seconds"] * scale)))
        else:
            # Give remaining time to steps without explicit times (or proportional if explicit >= total)
            remaining = total_target_sec - explicit_sum
            if remaining >= len(zero_indices) * 60:
                per_zero = remaining // len(zero_indices)
                for idx_z in zero_indices:
                    steps[idx_z]["duration_seconds"] = per_zero
            else:
                # Reserve 20% for un-timed steps, 80% scaled for timed steps
                untimed_total = max(len(zero_indices) * 60, int(total_target_sec * 0.25))
                timed_total = max(len(steps) * 30, total_target_sec - untimed_total)
                scale = timed_total / explicit_sum
                per_zero = untimed_total // len(zero_indices)
                for i, s in enumerate(steps):
                    if parsed_durs[i] == 0:
                        s["duration_seconds"] = per_zero
                    else:
                        s["duration_seconds"] = max(30, int(round(parsed_durs[i] * scale)))

        tags = r.get("tags") or {}
        cuisines = tags.get("cuisine") or []
        if not cuisines:
            cuisines = ["Global"]

        ratings_obj = r.get("ratings") or {}
        rating = float(ratings_obj.get("rating") or 0.0)
        rating_count = int(ratings_obj.get("count") or 0)

        skill_level = compute_skill_level(r, steps, cooking_time)

        cleaned.append(
            {
                "id": idx,
                "title": (r.get("title") or "Untitled Recipe").strip(),
                "description": (r.get("description") or "").strip(),
                "ingredients": r.get("ingredients") or [],
                "steps": steps,
                "cooking_time": cooking_time,
                "time_estimated": time_estimated,
                "servings": r.get("servings") or "4 servings",
                "rating": rating,
                "rating_count": rating_count,
                "cuisines": cuisines,
                "dietary": tags.get("special-consideration") or [],
                "techniques": tags.get("technique") or [],
                "equipment": tags.get("equipment") or [],
                "meal_types": tags.get("meal") or [],
                "simple_tags": tags.get("simple-cooking") or [],
                "ingredient_tags": tags.get("ingredient") or [],
                "dish_types": tags.get("type") or [],
                "skill_level": skill_level,
                "image_url": f"/recipe_images/{image_map[img_key]}",
            }
        )
        idx += 1

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False)

    print(f"Saved {len(cleaned)} cleaned recipes to {OUT_JSON}")


if __name__ == "__main__":
    main()
