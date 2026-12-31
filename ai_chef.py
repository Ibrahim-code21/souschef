import base64
import copy
import io
import json
import os
import re
import tempfile

import cv2
import numpy as np
import requests
from PIL import Image

import nutrition


FIX_MY_DISH_RULES = [
    {
        "keywords": ["salty", "salt", "oversalted"],
        "title": "Dish is Too Salty",
        "fixes": [
            "Add acid: squeeze in 1–2 teaspoons of lemon juice, lime juice, or vinegar — acidity masks saltiness.",
            "Dilute it: add unsalted broth, water, cream, or diced unsalted tomatoes (if it's a soup, stew, or sauce).",
            "Add bulk: stir in cooked unsalted rice, pasta, or peeled raw potato chunks (simmer 10 mins, then remove potatoes).",
            "Balance with a pinch of sugar or honey (especially in tomato or Asian sauces).",
        ],
    },
    {
        "keywords": ["spicy", "hot", "chili", "pepper", "burn"],
        "title": "Dish is Too Spicy",
        "fixes": [
            "Add dairy or fat: stir in yogurt, sour cream, heavy cream, coconut milk, or a pat of butter to coat capsaicin.",
            "Add sweetness: a teaspoon of honey, brown sugar, or ketchup softens heat.",
            "Add acid: lemon/lime juice or vinegar brightens and cuts the burn.",
            "Serve over plain rice, noodles, or bread to dilute each bite.",
        ],
    },
    {
        "keywords": ["watery", "thin", "runny", "soupy", "liquid"],
        "title": "Sauce or Curry is Too Watery",
        "fixes": [
            "Simmer uncovered on medium heat for 5–10 minutes to evaporate excess water.",
            "Make a cornstarch slurry: mix 1 tbsp cornstarch + 2 tbsp cold water, stir in, and simmer 2 minutes until glossy.",
            "Mash some of the dish's own beans, potatoes, or veggies right into the sauce to thicken naturally.",
        ],
    },
    {
        "keywords": ["thick", "paste", "gloppy", "sticky"],
        "title": "Sauce is Too Thick",
        "fixes": [
            "Whisk in warm water, broth, milk, or pasta cooking water 2 tablespoons at a time until silky.",
            "Remove from direct high heat so it stops reducing while you adjust.",
        ],
    },
    {
        "keywords": ["burnt", "scorched", "charred", "bottom"],
        "title": "Burnt the Bottom of the Pot",
        "fixes": [
            "STOP STIRRING immediately! Do not scrape the burnt bottom into the rest of the food.",
            "Carefully ladle the unburnt top portion into a clean pot.",
            "Add a splash of broth/water and a pinch of sugar or lemon to mask any smoky bitterness.",
        ],
    },
    {
        "keywords": ["bland", "tasteless", "flat", "boring", "flavorless"],
        "title": "Dish Tastes Bland or Flat",
        "fixes": [
            "Add salt a pinch at a time — salt unlocks existing flavors.",
            "Add acid: a squeeze of lemon, lime, or splash of vinegar wakes up flat dishes instantly.",
            "Add umami: a splash of soy sauce, Worcestershire, grated Parmesan, or tomato paste.",
            "Finish with fresh herbs, black pepper, or a drizzle of olive oil.",
        ],
    },
    {
        "keywords": ["curdled", "split", "separated", "broken"],
        "title": "Sauce Curdled or Separated",
        "fixes": [
            "Take it off the heat immediately.",
            "Whisk in 1–2 tablespoons of cold water or heavy cream vigorously until smooth.",
            "If needed, blend briefly with an immersion blender to re-emulsify.",
        ],
    },
    {
        "keywords": ["rice", "mushy", "undercooked", "crunchy"],
        "title": "Rice Issues (Too Wet or Undercooked)",
        "fixes": [
            "If undercooked/crunchy: sprinkle 2–3 tbsp hot water over the rice, cover tightly, and steam on lowest heat for 5–7 minutes.",
            "If too wet/mushy: uncover the pot on very low heat for 3–5 minutes, or spread on a baking sheet to steam off moisture.",
        ],
    },
    {
        "keywords": ["dry", "tough", "overcooked"],
        "title": "Meat or Dish Turned Out Dry",
        "fixes": [
            "Slice meat thinly against the grain and toss with warm pan juices, broth, or a quick butter-herb sauce.",
            "Serve with a creamy condiment (yogurt sauce, mayo, pesto, or gravy) to restore moisture.",
        ],
    },
    {
        "keywords": ["sour", "acidic", "tart", "vinegary"],
        "title": "Dish is Too Sour or Acidic",
        "fixes": [
            "Add a pinch of sugar, honey, or maple syrup (1/2 tsp at a time) to round out sharp acidity.",
            "Stir in a splash of cream, butter, coconut milk, or olive oil to soften the tang.",
            "For tomato sauces, a tiny pinch (1/8 tsp) of baking soda neutralizes excess acid — stir and wait for fizzing to stop.",
        ],
    },
    {
        "keywords": ["sweet", "sugary"],
        "title": "Dish is Too Sweet",
        "fixes": [
            "Add acid: squeeze in lemon/lime juice or a splash of apple cider or rice vinegar.",
            "Add a pinch of salt and a touch of heat (black pepper, chili flakes, or cayenne) to balance.",
            "Dilute with unsalted broth, water, or plain diced tomatoes.",
        ],
    },
    {
        "keywords": ["lumpy", "lumps", "clumpy"],
        "title": "Sauce or Gravy is Lumpy",
        "fixes": [
            "Take the pan off the heat and whisk vigorously.",
            "Pour the sauce through a fine-mesh strainer into a clean pot, pressing solids gently.",
            "Or blend for 10 seconds with an immersion blender until silky smooth.",
        ],
    },
    {
        "keywords": ["stick", "sticking", "stuck"],
        "title": "Food is Sticking to the Pan",
        "fixes": [
            "Wait 30–60 seconds before forcing it — proteins naturally release once a golden crust forms.",
            "Add a tablespoon of water, broth, or oil around the edges and gently slide a thin spatula underneath.",
            "Lower the heat slightly so sugars/starches don't glue to the surface.",
        ],
    },
    {
        "keywords": ["raw", "undercooked", "pink inside", "burnt outside"],
        "title": "Browned Outside, Undercooked Inside",
        "fixes": [
            "Lower the heat to medium-low and cover the pan with a lid for 3–5 minutes so trapped steam cooks the center.",
            "Or transfer the oven-safe skillet to a 350°F (175°C) oven until cooked through.",
        ],
    },
    {
        "keywords": ["greasy", "oily", "fatty"],
        "title": "Dish Turned Out Too Greasy or Oily",
        "fixes": [
            "Tilt the pan and spoon off excess oil from the surface, or dab gently with a folded paper towel.",
            "Add a squeeze of lemon juice or splash of vinegar — acidity cuts through heaviness.",
            "Stir in extra starchy veggies, rice, or beans to absorb the richness.",
        ],
    },
]

SUBSTITUTIONS = {
    "apple cider vinegar": "White wine vinegar, rice vinegar, or lemon juice (equal amount).",
    "all-purpose flour": "For thickening: half as much cornstarch. For baking: 1:1 gluten-free flour blend or cake flour.",
    "baking powder": "1/4 tsp baking soda + 1/2 tsp cream of tartar (or lemon juice) per 1 tsp baking powder.",
    "baking soda": "3x the amount of baking powder (note: may slightly affect browning).",
    "brown sugar": "1 cup white sugar + 1 tbsp molasses (or use white sugar + a drizzle of honey/maple syrup).",
    "buttermilk": "1 cup milk + 1 tbsp lemon juice or white vinegar (let sit 5 minutes).",
    "heavy cream": "3/4 cup milk + 1/4 cup melted butter (for cooking/sauces), or full-fat coconut milk.",
    "sour cream": "Equal amount of plain Greek yogurt.",
    "cream cheese": "Mascarpone, drained thick Greek yogurt, or blended ricotta with a pinch of salt.",
    "coconut milk": "Heavy cream, evaporated milk, or cashew cream in equal amounts.",
    "chicken broth": "Vegetable broth, beef broth, or 1 bouillon cube dissolved in 1 cup hot water.",
    "vegetable broth": "Chicken broth, mushroom broth, or water + a splash of soy sauce and herbs.",
    "tomato paste": "3 tbsp tomato sauce or passata (simmered down), or 1 tbsp ketchup in a pinch.",
    "crushed tomatoes": "Chopped fresh tomatoes (simmered 10 mins) or tomato passata/sauce.",
    "olive oil": "Avocado oil, canola/vegetable oil, or melted butter.",
    "white wine": "Chicken/vegetable broth + 1 tsp lemon juice or white wine vinegar.",
    "red wine": "Beef broth + 1 tsp balsamic or red wine vinegar.",
    "soy sauce": "Tamari, coconut aminos, or Worcestershire sauce + a pinch of salt.",
    "worcestershire": "Soy sauce + a splash of vinegar and a pinch of sugar.",
    "fish sauce": "Soy sauce + a squeeze of lime juice (or anchovy paste).",
    "oyster sauce": "Hoisin sauce, or soy sauce + a pinch of sugar and cornstarch.",
    "lemon juice": "Equal amount of lime juice or half the amount of white/apple cider vinegar.",
    "cornstarch": "2x the amount of all-purpose flour (e.g., 2 tbsp flour for 1 tbsp cornstarch).",
    "breadcrumbs": "Crushed crackers, crushed cornflakes, panko, or rolled oats.",
    "parmesan": "Pecorino Romano, Grana Padano, or nutritional yeast (for dairy-free).",
    "mayonnaise": "Plain Greek yogurt or sour cream + a squeeze of lemon and pinch of salt.",
    "vinegar": "Lemon or lime juice in equal amounts.",
    "ricotta": "Cottage cheese (blended smooth) or crumbled feta/paneer depending on the dish.",
    "mustard": "1 tsp dried mustard powder + 1 tsp vinegar/water, or a touch of horseradish.",
    "butter": "Equal amount of olive oil, neutral vegetable oil, or coconut oil.",
    "yogurt": "Sour cream or buttermilk in equal amounts.",
    "shallot": "Finely diced yellow or red onion + a tiny pinch of garlic.",
    "scallion": "Chives, finely sliced leek, or mild red onion.",
    "cilantro": "Fresh flat-leaf parsley + a squeeze of lime (if you dislike cilantro, parsley or basil works great).",
    "parsley": "Cilantro, chervil, or a smaller amount of dried Italian herbs.",
    "garlic": "1/8 tsp garlic powder per 1 fresh clove.",
    "ginger": "1/4 tsp ground ginger per 1 tbsp fresh grated ginger.",
    "honey": "Equal amount of maple syrup, agave, or brown sugar.",
    "maple syrup": "Honey, agave nectar, or brown sugar dissolved in a splash of warm water.",
    "vanilla extract": "Equal amount of vanilla bean paste, or 1/2 tsp almond extract (for a different nutty note).",
    "graham crackers": "Digestive biscuits, vanilla wafers, gingersnaps, or crushed shortbread cookies.",
    "pumpkin pie spice": "1 tsp cinnamon + 1/4 tsp ginger + 1/4 tsp nutmeg + a pinch of cloves or allspice.",
    "ground ginger": "1 tbsp freshly grated ginger per 1/4 tsp ground ginger, or a pinch of allspice/cinnamon.",
    "kosher salt": "Half the amount of fine table salt, or equal amount of flaky sea salt.",
    "sugar": "Equal amount of brown sugar, coconut sugar, or 3/4 the amount of honey/maple syrup (reduce liquid slightly).",
    "egg": "For baking: 1/4 cup mashed banana, applesauce, or 1 tbsp ground flaxseed + 3 tbsp water.",
    "milk": "Unsweetened oat, soy, or almond milk, or 1/2 evaporated milk + 1/2 water.",
}

NON_REPLACEABLE_INGREDIENTS = {
    "saffron": "Saffron has a unique floral aroma that can't truly be replicated (turmeric only mimics its yellow color).",
    "yeast": "Active/instant yeast is essential for leavening yeasted doughs and cannot be swapped 1:1 without changing the recipe.",
    "gelatin": "Gelatin provides a specific set and melt-in-the-mouth texture (agar-agar sets firmer and requires boiling).",
    "matzo": "Matzo is the defining base of matzo dishes and can't be replaced without making a different dish.",
}

CULINARY_TERMS = {
    "sauté": "Cook quickly in a small amount of hot oil or butter while stirring often.",
    "saute": "Cook quickly in a small amount of hot oil or butter while stirring often.",
    "simmer": "Cook in liquid just below a full boil — you should see small, gentle bubbles.",
    "al dente": "Cooked until tender, with a slight firm bite in the center (not mushy).",
    "whisk": "Beat rapidly with a fork or whisk to blend ingredients smoothly.",
    "fold": "Gently scoop from the bottom and turn over the top so you don't knock out air.",
    "deglaze": "Pour liquid (broth, wine, or water) into a hot pan and scrape up the tasty browned bits stuck to the bottom.",
    "blanch": "Boil briefly (1–2 mins), then plunge into ice water to keep veggies bright and crisp.",
    "braise": "Brown food first, then cook slowly in a covered pot with a small amount of liquid.",
    "sear": "Cook the surface at high heat without moving it for a couple minutes to get a brown, flavorful crust.",
    "mince": "Chop into very tiny, fine pieces.",
    "zest": "Grate only the colorful outer peel of citrus (avoid the bitter white pith underneath).",
    "reduce": "Simmer uncovered so water evaporates and the sauce thickens and concentrates.",
    "knead": "Press, fold, and stretch dough with the heel of your hand until smooth and elastic.",
    "dredge": "Lightly coat food in flour, breadcrumbs, or cornstarch before frying.",
    "julienne": "Cut into thin, matchstick-sized strips.",
    "temper": "Slowly whisk a little hot liquid into eggs/dairy first so they warm up gently without scrambling.",
    "emulsify": "Whisk two liquids that normally separate (like oil and vinegar) until smooth and creamy.",
    "parboil": "Partially boil food for a few minutes before finishing it another way (like roasting or frying).",
}

COMMON_PANTRY_WORDS = [
    "chicken", "beef", "pork", "shrimp", "salmon", "egg", "eggs", "tofu",
    "tomato", "tomatoes", "onion", "onions", "garlic", "spinach", "broccoli",
    "carrot", "carrots", "potato", "potatoes", "pepper", "peppers", "mushroom",
    "mushrooms", "zucchini", "avocado", "lemon", "lime", "cheese", "butter",
    "milk", "cream", "yogurt", "pasta", "rice", "bread", "flour", "beans",
    "cilantro", "basil", "parsley", "ginger", "chili", "corn",
]


class AIChef:
    """SousChef AI: grounded recipe retrieval, mishap rescue, substitutions, step simplification, and media analysis."""

    def __init__(self, recipes: list[dict]):
        self.recipes = recipes

    def respond(
        self,
        message: str,
        mode: str = "auto",
        context: dict | None = None,
        history: list[dict] | None = None,
    ) -> dict:
        msg = (message or "").strip()
        ctx = context or {}
        hist = [
            {"role": str(m.get("role", "user")), "text": str(m.get("text", ""))}
            for m in (history or [])[-8:]
            if isinstance(m, dict) and m.get("text")
        ]
        if not msg and not ctx.get("step_text"):
            return {
                "reply": (
                    "Hi! I'm **SousChef AI**. I can help you:\n"
                    "• **Fix a kitchen mishap** (too salty, watery, burnt, lumpy)\n"
                    "• **Swap missing ingredients** (e.g. \"no buttermilk\")\n"
                    "• **Simplify a confusing step** (paste a step or click Simplify Step)\n"
                    "• **Answer questions about the recipe you're viewing** or **find recipes** from ingredients"
                ),
                "recipes": [],
            }

        lower = msg.lower()
        api_key = os.environ.get("GEMINI_API_KEY")

        # 1. Step Simplification / Explanation (explicit mode or step/jargon question)
        step_triggers = [
            "simplify", "explain", "break down", "don't understand", "dont understand",
            "confused", "what does", "what is", "how do i", "step ",
        ]
        if mode == "simplify" or ctx.get("step_text") or any(t in lower for t in step_triggers):
            target_step = (ctx.get("step_text") or msg).strip()
            recipe_title = ctx.get("recipe_title") or ""
            if api_key:
                gem_reply = self._call_gemini_assistant(
                    msg or f"Simplify this step: {target_step}", ctx, api_key, hist
                )
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}
            return self._simplify_step(target_step, recipe_title, msg)

        # 2. Check Fix-My-Dish Mishaps
        if mode == "fix" or any(
            kw in lower
            for rule in FIX_MY_DISH_RULES
            for kw in rule["keywords"]
        ):
            for rule in FIX_MY_DISH_RULES:
                if any(kw in lower for kw in rule["keywords"]):
                    bullets = "\n".join(f"• {f}" for f in rule["fixes"])
                    return {
                        "reply": f"**{rule['title']} — Quick Fixes:**\n{bullets}",
                        "recipes": [],
                    }

        # 3. Check Ingredient Substitutions (match longest key first)
        sub_triggers = [
            "substitute", "replace", "instead of", "no ", "out of",
            "don't have", "dont have", "missing", "swap", "alternative",
        ]
        if mode == "substitute" or any(phrase in lower for phrase in sub_triggers):
            target_ing = (ctx.get("ingredient") or "").strip()
            recipe_title = (ctx.get("recipe_title") or "").strip()
            search_text = f"{target_ing} {msg}".lower()

            if api_key and target_ing:
                gem_reply = self._call_gemini_assistant(
                    msg or f"Can I replace '{target_ing}' in '{recipe_title}'? If yes, give exact swaps; if it cannot be replaced, clearly say so.",
                    ctx,
                    api_key,
                    hist,
                )
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}

            # Check if ingredient is explicitly non-replaceable
            for item, reason in NON_REPLACEABLE_INGREDIENTS.items():
                if item in search_text:
                    return {
                        "reply": f"**Cannot Replace {item.title()}:**\n• {reason}",
                        "recipes": [],
                    }

            # Check if ingredient is the core namesake of the recipe
            if target_ing and recipe_title:
                title_words = {
                    w for w in re.findall(r"[a-zA-Z]{4,}", recipe_title.lower())
                    if w not in {"with", "from", "style", "easy", "quick", "baked", "roasted", "grilled", "fried"}
                }
                ing_words = set(re.findall(r"[a-zA-Z]{4,}", target_ing.lower()))
                core_overlap = title_words & ing_words
                if core_overlap:
                    core_name = ", ".join(sorted(core_overlap)).title()
                    return {
                        "reply": (
                            f"**Cannot Replace {target_ing}:**\n"
                            f"• **{core_name}** is a core defining ingredient of **{recipe_title}** — "
                            "replacing it would fundamentally change the dish into something else."
                        ),
                        "recipes": [],
                    }

            for item in sorted(SUBSTITUTIONS.keys(), key=len, reverse=True):
                if item in search_text:
                    return {
                        "reply": f"**Substitute for {item.title()}:**\n• {SUBSTITUTIONS[item]}",
                        "recipes": [],
                    }

            if api_key:
                gem_reply = self._call_gemini_assistant(msg, ctx, api_key, hist)
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}

            if target_ing:
                return {
                    "reply": (
                        f"**No Direct 1:1 Swap Found for {target_ing}:**\n"
                        "• I don't have a reliable substitute for this specific ingredient. "
                        "If it's a garnish or optional topping, you can skip it; otherwise it's best to use it as written."
                    ),
                    "recipes": [],
                }

            common = ", ".join(sorted(list(SUBSTITUTIONS.keys())[:14]))
            return {
                "reply": (
                    "Tell me which ingredient you're missing and I'll suggest a swap (or let you know if it can't be replaced)! "
                    f"I have instant swaps for **{common}**, and many more."
                ),
                "recipes": [],
            }

        # 3b. Active-recipe & multi-turn context-aware answers
        if ctx.get("recipe_title") and any(
            kw in lower
            for kw in (
                "this recipe", "this dish", "prep", "ahead", "store", "leftover",
                "how many steps", "how long", "calorie", "protein", "macro",
                "tips", "allergy", "gluten", "vegan", "vegetarian", "dairy",
                "spicy", "serve", "pairing", "side", "more", "why",
            )
        ):
            if api_key:
                gem_reply = self._call_gemini_assistant(msg, ctx, api_key, hist)
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}
            return self._answer_recipe_context_question(msg, ctx, hist)

        # 4. Grounded Ingredient-Based Recipe Search
        tokens = [
            t.strip()
            for t in re.split(r"[,\s]+", re.sub(r"[^a-zA-Z0-9,\s]", " ", lower))
            if len(t.strip()) >= 3 and t.strip() not in {
                "have", "with", "what", "can", "cook", "make", "recipe", "recipes",
                "some", "got", "and", "the", "for", "need", "use", "using", "help",
            }
        ]

        if not tokens:
            if api_key:
                gem_reply = self._call_gemini_assistant(msg, ctx, api_key, hist)
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}
            return {
                "reply": (
                    "Ask me to **fix a mishap** (\"too salty\"), **swap an ingredient** (\"no buttermilk\"), "
                    "**simplify a step**, or list 2–3 ingredients you have!"
                ),
                "recipes": [],
            }

        top = self._search_by_ingredients(tokens, limit=4)
        if not top:
            if api_key:
                gem_reply = self._call_gemini_assistant(msg, ctx, api_key, hist)
                if gem_reply:
                    return {"reply": gem_reply, "recipes": []}
            return {
                "reply": f"I couldn't find an exact match for **{', '.join(tokens)}** in the {len(self.recipes)} recipes. Try fewer or simpler ingredients.",
                "recipes": [],
            }

        return {
            "reply": f"Here are {len(top)} grounded recipes matching **{', '.join(tokens)}**:",
            "recipes": top,
        }

    @staticmethod
    def _answer_recipe_context_question(msg: str, ctx: dict, hist: list[dict]) -> dict:
        lower = msg.lower()
        title = ctx.get("recipe_title") or "this recipe"
        ingredients = ctx.get("ingredients") or []
        steps = ctx.get("steps") or []
        ing_joined = " ".join(str(x) for x in ingredients).lower()

        if "prep" in lower or "ahead" in lower:
            chop_items = [i for i in ingredients if any(k in i.lower() for k in ("onion", "garlic", "ginger", "carrot", "pepper", "herb", "cilantro", "parsley", "tomato"))][:4]
            sample = ", ".join(chop_items) if chop_items else "all aromatics and spices"
            return {
                "reply": (
                    f"**Prep-Ahead Tips for {title}:**\n"
                    f"• Chop and portion {sample} up to 24 hours ahead in airtight containers.\n"
                    "• Pre-measure dry spices into a small bowl so cooking flows smoothly once heat is on."
                ),
                "recipes": [],
            }
        if "gluten" in lower or "dairy" in lower or "vegetarian" in lower or "vegan" in lower:
            flags = []
            if any(w in ing_joined for w in ("flour", "pasta", "bread", "naan", "roti", "soy sauce", "noodles")):
                flags.append("contains wheat/gluten sources")
            if any(w in ing_joined for w in ("butter", "cream", "milk", "yogurt", "cheese", "ghee", "paneer", "khoya")):
                flags.append("contains dairy")
            if any(w in ing_joined for w in ("chicken", "beef", "mutton", "lamb", "pork", "shrimp", "fish", "bacon", "sausage")):
                flags.append("contains meat/seafood")
            summary = "; ".join(flags) if flags else "looks naturally free of wheat, dairy, and meat based on its listed ingredients"
            return {
                "reply": (
                    f"**Dietary Check for {title}:**\n"
                    f"• Based on the {len(ingredients)} ingredients, it **{summary}**.\n"
                    "• Use the **AI Remix** buttons inside the recipe to generate a Vegetarian or Dairy-Free version!"
                ),
                "recipes": [],
            }
        if "store" in lower or "leftover" in lower:
            return {
                "reply": (
                    f"**Storing Leftovers ({title}):**\n"
                    "• Cool within 2 hours and refrigerate in a sealed container for 3–4 days.\n"
                    "• Reheat gently over medium-low heat with a splash of water or broth so sauces stay glossy."
                ),
                "recipes": [],
            }
        if "serve" in lower or "pairing" in lower or "side" in lower:
            return {
                "reply": (
                    f"**Serving Ideas for {title}:**\n"
                    "• Pair rich or spiced dishes with warm flatbread/naan, steamed basmati rice, or a crisp cucumber-herb salad.\n"
                    "• A squeeze of fresh lemon or cool yogurt raita balances bold flavors nicely."
                ),
                "recipes": [],
            }

        step_count = len(steps) if steps else "several"
        cur = f" (currently on Step {ctx['current_step']})" if ctx.get("current_step") else ""
        prior = f" Following up on your question" if hist else ""
        return {
            "reply": (
                f"**Chef Notes for {title}{cur}:**{prior}\n"
                f"• This dish has **{len(ingredients)} ingredients** and **{step_count} steps**.\n"
                "• Prep aromatics before heating your pan, taste for salt/acidity right before serving, and ask me about any specific ingredient swap or step!"
            ),
            "recipes": [],
        }

    def _simplify_step(self, step_text: str, recipe_title: str = "", user_question: str = "") -> dict:
        """Break a cooking instruction into simple numbered mini-steps and explain jargon."""
        clean = re.sub(r"^(simplify|explain|break down|help with)\s*:?\s*", "", step_text, flags=re.IGNORECASE).strip()
        if not clean:
            clean = step_text

        # Split into bite-sized clauses on sentences, semicolons, or ", then "
        raw_parts = re.split(r"(?<=[.!?])\s+|;\s+|,\s+then\s+", clean)
        parts = [p.strip().rstrip(".") for p in raw_parts if p and p.strip()]

        # Further split very long clauses on ", and "
        mini_steps = []
        for p in parts:
            if len(p) > 110 and ", and " in p:
                sub_parts = [sp.strip() for sp in p.split(", and ") if sp.strip()]
                mini_steps.extend(sub_parts)
            else:
                mini_steps.append(p)

        # Find any culinary jargon in either the step or the user's question
        combined_lower = f"{clean} {user_question}".lower()
        found_terms = []
        seen_defs = set()
        for term, definition in CULINARY_TERMS.items():
            if re.search(rf"\b{re.escape(term)}\b", combined_lower) and definition not in seen_defs:
                seen_defs.add(definition)
                found_terms.append((term, definition))

        lines = []
        if recipe_title:
            lines.append(f"**SousChef AI — Step Breakdown ({recipe_title}):**")
        else:
            lines.append("**SousChef AI — Simple Step-by-Step Breakdown:**")

        if len(mini_steps) > 1 or len(clean) > 45:
            for i, st in enumerate(mini_steps, start=1):
                formatted = st[0].upper() + st[1:] if len(st) > 1 else st.upper()
                lines.append(f"{i}. {formatted}.")

        if found_terms:
            lines.append("\n**Quick Term Guide:**")
            for term, definition in found_terms[:5]:
                lines.append(f"• **{term.title()}**: {definition}")
        elif len(mini_steps) <= 1 and len(clean) <= 45:
            lines.append("• Take it slow on medium heat, prep your ingredients before turning on the burner, and taste as you go!")

        return {"reply": "\n".join(lines), "recipes": []}

    @staticmethod
    def _call_gemini_assistant(
        message: str,
        context: dict,
        api_key: str,
        history: list[dict] | None = None,
    ) -> str:
        """Optional Gemini text helper with full active-recipe and multi-turn conversation context."""
        ctx_parts = []
        if context.get("recipe_title"):
            ctx_parts.append(f"Active Recipe: {context['recipe_title']}")
        if context.get("ingredients"):
            ctx_parts.append("Ingredients: " + "; ".join(str(x) for x in context["ingredients"][:25]))
        if context.get("steps"):
            steps_preview = "; ".join(
                f"Step {s.get('step_number', i+1)}: {s.get('text', '')}"
                for i, s in enumerate(context["steps"][:12])
                if isinstance(s, dict)
            )
            if steps_preview:
                ctx_parts.append(f"Method: {steps_preview}")
        if context.get("current_step"):
            ctx_parts.append(f"User is currently on Step #{context['current_step']}")
        if context.get("step_number"):
            ctx_parts.append(f"Step #{context['step_number']}")
        if context.get("step_text"):
            ctx_parts.append(f"Step text: {context['step_text']}")
        if context.get("dietary_prefs"):
            ctx_parts.append(f"Dietary preferences: {context['dietary_prefs']}")

        hist_lines = []
        for h in (history or [])[-6:]:
            role = "Cook" if h.get("role") == "user" else "SousChef AI"
            hist_lines.append(f"{role}: {h.get('text', '')}")

        ctx_block = "\n".join(ctx_parts)
        hist_block = ("\nRecent conversation:\n" + "\n".join(hist_lines)) if hist_lines else ""
        prompt = (
            "You are SousChef AI, a warm, encouraging, stove-side cooking assistant. "
            "Keep answers concise, practical, and easy to follow using bullet points or numbered steps.\n"
            f"{ctx_block}{hist_block}\nUser request: {message}"
        ).strip()
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=15)
            if resp.status_code != 200:
                return ""
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            return ""

    def _search_by_ingredients(self, tokens: list[str], limit: int = 4) -> list[dict]:
        scored = []
        clean_tokens = [t.lower().strip() for t in tokens if t.strip()]
        for r in self.recipes:
            ing_text = " ".join(r.get("ingredients", [])).lower()
            title_text = r.get("title", "").lower()
            matched = [t for t in clean_tokens if t in ing_text or t in title_text]
            if matched:
                score = len(matched) * 10 - len(r.get("ingredients", [])) * 0.2
                if r.get("skill_level") in ("Absolute Beginner", "Easy"):
                    score += 2
                scored.append((score, matched, r))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for _, matched, r in scored[:limit]:
            rec = dict(r)
            rec["matched_ingredients"] = matched
            results.append(rec)
        return results

    def analyze_media(self, file_bytes: bytes, filename: str) -> dict:
        """Analyze an uploaded image or video to extract likely ingredients."""
        ext = os.path.splitext(filename or "")[1].lower()
        is_video = ext in {".mp4", ".mov", ".avi", ".webm", ".mkv"}
        frames = []

        try:
            if is_video:
                with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                    tmp.write(file_bytes)
                    tmp_path = tmp.name
                try:
                    cap = cv2.VideoCapture(tmp_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
                    indices = (
                        [0, max(0, total_frames // 2), max(0, total_frames - 2)]
                        if total_frames > 2
                        else [0]
                    )
                    for idx in indices:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                        ok, frame = cap.read()
                        if ok and frame is not None:
                            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            frames.append(Image.fromarray(rgb))
                    cap.release()
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
            else:
                img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
                frames.append(img)
        except Exception as exc:
            return {
                "ingredients": ["onion", "garlic", "tomato"],
                "media_type": "video" if is_video else "image",
                "source": "fallback",
                "note": f"Could not decode media ({exc}). Loaded starter ingredients — please edit as needed.",
            }

        # Tier 1: Gemini Vision API if GEMINI_API_KEY is configured
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key and frames:
            detected = self._call_gemini_vision(frames, api_key)
            if detected:
                return {
                    "ingredients": detected,
                    "media_type": "video" if is_video else "image",
                    "source": "gemini_vision",
                    "note": "Detected via Gemini Vision. Edit any ingredient below if needed.",
                }

        # Tier 2: Offline local frame color + filename heuristic analyzer
        detected = self._local_visual_heuristic(frames, filename)
        return {
            "ingredients": detected,
            "media_type": "video" if is_video else "image",
            "source": "local_analyzer",
            "note": (
                f"Analyzed {len(frames)} {'video frame(s)' if is_video else 'image'} locally. "
                "Review and edit any ingredients below before creating your dish."
            ),
        }

    @staticmethod
    def _call_gemini_vision(frames: list[Image.Image], api_key: str) -> list[str]:
        parts = [
            {
                "text": (
                    "List only the food ingredients visible in these images as a JSON array "
                    "of short lowercase strings, e.g. [\"tomato\", \"garlic\", \"chicken\"]. "
                    "Return ONLY the JSON array."
                )
            }
        ]
        for img in frames[:3]:
            copy = img.copy()
            copy.thumbnail((768, 768))
            buf = io.BytesIO()
            copy.save(buf, format="JPEG", quality=80)
            b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64}})

        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            resp = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=20)
            if resp.status_code != 200:
                return []
            text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            match = re.search(r"\[.*\]", text, re.DOTALL)
            if match:
                arr = json.loads(match.group(0))
                return [str(x).strip().lower() for x in arr if str(x).strip()]
        except Exception:
            return []
        return []

    @staticmethod
    def _local_visual_heuristic(frames: list[Image.Image], filename: str) -> list[str]:
        detected = []
        lower_name = (filename or "").lower()
        for word in COMMON_PANTRY_WORDS:
            if word in lower_name and word not in detected:
                detected.append(word)

        if frames:
            img_rgb = np.asarray(frames[0].resize((160, 160)), dtype=np.uint8)
            hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
            h = hsv[:, :, 0].astype(np.float32)  # 0..179 in OpenCV
            s = hsv[:, :, 1].astype(np.float32)  # 0..255
            v = hsv[:, :, 2].astype(np.float32)  # 0..255

            # Grayscale Laplacian variance for fine texture (chopped herbs, marbling, diced bits)
            gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 60, 150)

            # Deep crimson/red meat vs bright orange-red tomato
            deep_red_mask = ((h <= 8) | (h >= 168)) & (s > 120) & (v > 70) & (v < 220)
            deep_red_ratio = float(np.mean(deep_red_mask))

            # Dark leafy green (parsley, herbs) vs olive-green (capers, pickles)
            dark_green_mask = (h >= 38) & (h <= 85) & (s > 60) & (v >= 30) & (v < 140)
            olive_green_mask = (h >= 22) & (h < 42) & (s > 55) & (v >= 55) & (v < 185)
            dark_green_ratio = float(np.mean(dark_green_mask))
            olive_green_ratio = float(np.mean(olive_green_mask))

            # Golden yellow (mustard, lemon, egg yolk)
            yellow_mask = (h >= 16) & (h <= 30) & (s > 100) & (v > 120)
            yellow_ratio = float(np.mean(yellow_mask))

            # Very dark brown sauce (soy sauce / worcestershire)
            dark_sauce_mask = (s > 25) & (v >= 15) & (v < 65)
            dark_sauce_ratio = float(np.mean(dark_sauce_mask))

            # Pinkish-purple (shallot / red onion)
            pink_purple_mask = ((h >= 140) & (h <= 170)) & (s > 25) & (s < 140) & (v > 110)
            pink_purple_ratio = float(np.mean(pink_purple_mask))

            if deep_red_ratio > 0.04:
                # Check edge density inside red region (marbling/texture -> beef steak)
                red_edges = float(np.mean(edges[deep_red_mask] > 0)) if np.any(deep_red_mask) else 0
                if red_edges > 0.05:
                    detected.append("beef steak")
                else:
                    detected.append("tomato")

            if dark_green_ratio > 0.012:
                detected.append("fresh parsley")
            if olive_green_ratio > 0.015:
                detected.append("capers / pickles")
            if pink_purple_ratio > 0.01:
                detected.append("shallot")
            if yellow_ratio > 0.008 and dark_sauce_ratio > 0.015:
                detected.append("mustard")
                detected.append("worcestershire sauce")
            elif yellow_ratio > 0.04:
                detected.append("lemon")

        # Fallback if image had very few distinct food colors
        if not detected:
            detected = ["onion", "garlic", "olive oil"]

        seen = set()
        unique = []
        for item in detected:
            if item not in seen:
                seen.add(item)
                unique.append(item)
        return unique[:8]

    def create_custom_dish(self, ingredients: list) -> dict:
        """Build multiple customized dish options across different cuisines plus grounded matches."""
        parsed_items = []
        for item in ingredients:
            if isinstance(item, dict):
                name = str(item.get("name") or "").strip()
                portion = str(item.get("portion") or "").strip()
                if name:
                    parsed_items.append({"name": name, "portion": portion})
            elif isinstance(item, str) and item.strip():
                parsed_items.append({"name": item.strip(), "portion": ""})

        if not parsed_items:
            parsed_items = [
                {"name": "garlic", "portion": "2 cloves"},
                {"name": "onion", "portion": "1 medium"},
                {"name": "olive oil", "portion": "1 tbsp"},
            ]

        clean_names = [p["name"] for p in parsed_items]
        display_ingredients = [
            f"{p['portion']} {p['name']}".strip() for p in parsed_items
        ]

        similar = self._search_by_ingredients(clean_names, limit=6)
        base_img = (
            similar[0]["image_url"]
            if similar
            else "/recipe_images/3-ingredient-cacio-e-pepe-pasta-with-cheese-and-pepper.jpg"
        )

        title_items = ", ".join(i.title() for i in clean_names[:3])
        if len(clean_names) > 3:
            title_items += f" & {len(clean_names) - 3} More"

        full_ingredients = list(display_ingredients)
        if not any("oil" in x.lower() for x in full_ingredients):
            full_ingredients.append("1 tbsp olive oil")
        if not any("salt" in x.lower() for x in full_ingredients):
            full_ingredients.append("Salt & black pepper to taste")

        prep_list = ", ".join(display_ingredients[:4])
        joined_lower = " ".join(clean_names).lower()
        has_beef = any(w in joined_lower for w in ["beef", "steak"])

        cuisine_variants = [
            {
                "cuisine": "French",
                "title": f"French Bistro {'Pan-Seared Steak' if has_beef else 'Skillet Sauté'} with {title_items}",
                "desc": "Classic French pan-sauce technique using your exact portioned ingredients.",
                "time": 20,
                "steps": [
                    {"step_number": 1, "text": f"Prep and measure ({prep_list}). Pat any protein dry for a better sear.", "duration_seconds": 240},
                    {"step_number": 2, "text": "Heat oil or butter in a heavy skillet over medium-high heat until shimmering.", "duration_seconds": 120},
                    {"step_number": 3, "text": f"Sear main ingredients ({', '.join(display_ingredients[:2])}) until deeply browned, then transfer to a warm plate.", "duration_seconds": 360},
                    {"step_number": 4, "text": f"Lower heat to medium, add remaining aromatics/sauces ({', '.join(display_ingredients[2:]) if len(display_ingredients) > 2 else 'seasonings'}) and a splash of water/broth to deglaze the pan.", "duration_seconds": 300},
                    {"step_number": 5, "text": "Spoon the glossy pan sauce over the dish and serve warm.", "duration_seconds": 180},
                ],
            },
            {
                "cuisine": "Italian",
                "title": f"Italian-Style Herb & Garlic {'Tagliata' if has_beef else 'Skillet'} with {title_items}",
                "desc": "Bright, rustic Italian preparation highlighting olive oil, herbs, and bold aromatics.",
                "time": 20,
                "steps": [
                    {"step_number": 1, "text": f"Prep and chop ({prep_list}) evenly.", "duration_seconds": 240},
                    {"step_number": 2, "text": "Warm olive oil in a wide pan over medium heat.", "duration_seconds": 120},
                    {"step_number": 3, "text": f"Sauté aromatics and main ingredients ({', '.join(display_ingredients[:2])}) until golden and fragrant.", "duration_seconds": 360},
                    {"step_number": 4, "text": f"Toss in remaining ingredients ({', '.join(display_ingredients[2:]) if len(display_ingredients) > 2 else 'fresh herbs'}) and simmer gently to meld flavors.", "duration_seconds": 300},
                    {"step_number": 5, "text": "Finish with a drizzle of olive oil and cracked black pepper. Serve immediately.", "duration_seconds": 180},
                ],
            },
            {
                "cuisine": "Asian Fusion",
                "title": f"Savory Wok-Seared {'Beef' if has_beef else 'Medley'} with {title_items}",
                "desc": "Quick high-heat stir-fry style dish with savory glaze.",
                "time": 15,
                "steps": [
                    {"step_number": 1, "text": f"Slice and measure ({prep_list}) into thin, quick-cooking pieces.", "duration_seconds": 240},
                    {"step_number": 2, "text": "Heat oil in a wok or large skillet over high heat until just smoking.", "duration_seconds": 90},
                    {"step_number": 3, "text": f"Sear ({', '.join(display_ingredients[:2])}) undisturbed for 2 minutes, then toss briskly.", "duration_seconds": 240},
                    {"step_number": 4, "text": f"Add remaining ingredients ({', '.join(display_ingredients[2:]) if len(display_ingredients) > 2 else 'seasonings'}) and stir-fry until glazed and tender.", "duration_seconds": 240},
                    {"step_number": 5, "text": "Plate hot over rice, noodles, or greens.", "duration_seconds": 90},
                ],
            },
            {
                "cuisine": "Mediterranean",
                "title": f"Mediterranean Pan-Roasted Dish with {title_items}",
                "desc": "Vibrant, balanced skillet meal with bright, tangy notes.",
                "time": 25,
                "steps": [
                    {"step_number": 1, "text": f"Prep and portion ({prep_list}).", "duration_seconds": 300},
                    {"step_number": 2, "text": "Warm olive oil in a skillet over medium heat.", "duration_seconds": 120},
                    {"step_number": 3, "text": f"Cook ({', '.join(display_ingredients[:2])}) until browned and aromatic.", "duration_seconds": 420},
                    {"step_number": 4, "text": f"Fold in ({', '.join(display_ingredients[2:]) if len(display_ingredients) > 2 else 'herbs & seasoning'}) and simmer covered for 5 minutes.", "duration_seconds": 480},
                    {"step_number": 5, "text": "Taste, adjust salt/acidity, and serve warm.", "duration_seconds": 180},
                ],
            },
        ]

        custom_dishes = []
        for idx, var in enumerate(cuisine_variants):
            img_for_var = (
                similar[idx]["image_url"] if idx < len(similar) else base_img
            )
            custom_dishes.append(
                {
                    "id": -(idx + 1),
                    "is_custom": True,
                    "title": var["title"],
                    "description": var["desc"],
                    "ingredients": full_ingredients,
                    "steps": var["steps"],
                    "cooking_time": var["time"],
                    "time_estimated": True,
                    "servings": "2 servings",
                    "rating": 0,
                    "rating_count": 0,
                    "cuisines": [var["cuisine"]],
                    "skill_level": "Absolute Beginner",
                    "image_url": img_for_var,
                }
            )

        all_dishes = custom_dishes + similar
        possible_cuisines = []
        seen_c = set()
        for d in all_dishes:
            for c in d.get("cuisines", []):
                if c not in seen_c:
                    seen_c.add(c)
                    possible_cuisines.append(c)

        return {
            "possible_cuisines": possible_cuisines,
            "dishes": all_dishes,
            "custom_recipe": custom_dishes[0],
            "similar_recipes": similar,
        }

    # ---------------- Aisle Classification ----------------
    @staticmethod
    def classify_aisle(ingredient_text: str) -> str:
        lower = (ingredient_text or "").lower()
        if any(w in lower for w in ("chicken", "beef", "mutton", "lamb", "pork", "turkey", "shrimp", "salmon", "fish", "tuna", "bacon", "sausage", "keema", "qeema", "paya")):
            return "Meat & Seafood"
        if any(w in lower for w in ("milk", "yogurt", "cream", "butter", "cheese", "egg", "ghee", "paneer", "khoya", "ricotta", "mozzarella", "parmesan")):
            return "Dairy & Eggs"
        if any(w in lower for w in ("onion", "garlic", "ginger", "tomato", "potato", "spinach", "carrot", "pepper", "chili", "cilantro", "parsley", "mint", "lemon", "lime", "apple", "banana", "okra", "bhindi", "eggplant", "zucchini", "broccoli", "cauliflower", "cabbage", "mushroom", "lettuce", "avocado", "scallion", "peas")):
            return "Produce"
        if any(w in lower for w in ("rice", "pasta", "penne", "spaghetti", "bread", "naan", "roti", "flour", "atta", "besan", "oats", "tortilla", "bun", "wrapper", "noodle", "quinoa", "suji", "semolina")):
            return "Grains & Bakery"
        return "Pantry & Spices"

    # ---------------- One-Click AI Recipe Remixer ----------------
    def remix_recipe(self, recipe: dict, remix_type: str) -> dict:
        aliases = {
            "high_protein": "higher_protein",
            "quick_25": "faster",
        }
        rtype = aliases.get((remix_type or "").strip().lower(), (remix_type or "").strip().lower())
        labels = {
            "vegetarian": "Vegetarian Remix",
            "dairy_free": "Dairy-Free Remix",
            "higher_protein": "Higher Protein Remix",
            "faster": "Quick 25-Min Remix",
            "spicier": "Spicier Remix",
        }
        if rtype not in labels:
            raise ValueError(f"Unsupported remix_type: {remix_type}")

        remixed = copy.deepcopy(recipe)
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            gem = self._call_gemini_remix(remixed, rtype, labels[rtype], api_key)
            if gem:
                remixed["title"] = gem["title"]
                remixed["description"] = gem["description"]
                remixed["ingredients"] = gem["ingredients"]
                remixed["steps"] = gem["steps"]
                if rtype == "faster":
                    remixed["cooking_time"] = min(25, int(remixed.get("cooking_time", 25)))
                remixed["remix_label"] = labels[rtype]
                remixed["remix_summary"] = gem["summary"]
                remixed["is_remixed"] = True
                self._attach_nutrition(remixed)
                return remixed

        ingredients = list(remixed.get("ingredients") or [])
        steps = [dict(s) for s in (remixed.get("steps") or [])]
        changes: list[str] = []

        if rtype == "vegetarian":
            swaps = [
                (r"\b(boneless,?\s*skinless\s+)?chicken\s*(breast|breasts|thighs|thigh|quarters|pieces)?\b", "firm paneer or extra-firm tofu, cubed"),
                (r"\b(ground\s+)?(beef|lamb|mutton|pork|turkey)\b", "cooked lentils and chopped cremini mushrooms"),
                (r"\bbeef\s+(stew meat|shank|trotters|paya|roast)\b", "hearty chickpeas and portobello mushrooms"),
                (r"\b(shrimp|prawns|salmon|cod|fish fillets?)\b", "extra-firm tofu, pressed and cubed"),
                (r"\b(bacon|pancetta|sausage|ham)\b", "smoked paprika-roasted mushrooms"),
                (r"\b(chicken|beef)\s+(broth|stock)\b", "vegetable broth"),
            ]
            new_ings = []
            for line in ingredients:
                updated = line
                for pat, rep in swaps:
                    if re.search(pat, updated, re.I):
                        updated = re.sub(pat, rep, updated, flags=re.I)
                        changes.append(f"Swapped animal protein in '{line}' to {rep}")
                new_ings.append(updated)
            ingredients = new_ings
            for s in steps:
                s["text"] = re.sub(r"\b(chicken|beef|mutton|lamb|pork|shrimp|fish|meat)\b", "paneer/tofu & vegetables", s.get("text", ""), flags=re.I)
            dietary = set(remixed.get("dietary") or [])
            dietary.add("Vegetarian")
            remixed["dietary"] = sorted(dietary)
            summary = f"Converted to vegetarian ({len(changes) or 1} plant-based swap{'s' if len(changes) != 1 else ''})."

        elif rtype == "dairy_free":
            swaps = [
                (r"\b(unsalted |salted |melted )?(butter|ghee)\b", "extra-virgin olive oil"),
                (r"\bheavy (whipping )?cream\b", "full-fat canned coconut milk"),
                (r"\b(plain |greek )?yogurt\b", "unsweetened dairy-free coconut yogurt"),
                (r"\bsour cream\b", "dairy-free sour cream or cashew cream"),
                (r"\b(whole |skim |low-fat )?milk\b", "unsweetened oat milk"),
                (r"\b(parmesan|cheddar|mozzarella|feta|paneer|ricotta|cheese)\b", "nutritional yeast or dairy-free cheese"),
                (r"\bkhoya\s*(\(mawa\))?\b", "toasted almond flour + coconut cream"),
            ]
            new_ings = []
            for line in ingredients:
                updated = line
                for pat, rep in swaps:
                    if re.search(pat, updated, re.I):
                        updated = re.sub(pat, rep, updated, flags=re.I)
                        changes.append(rep)
                new_ings.append(updated)
            ingredients = new_ings
            for s in steps:
                s["text"] = re.sub(r"\b(butter|ghee)\b", "olive oil", s.get("text", ""), flags=re.I)
                s["text"] = re.sub(r"\b(heavy cream|cream)\b", "coconut milk", s.get("text", ""), flags=re.I)
                s["text"] = re.sub(r"\byogurt\b", "coconut yogurt", s.get("text", ""), flags=re.I)
            dietary = set(remixed.get("dietary") or [])
            dietary.add("Dairy Free")
            remixed["dietary"] = sorted(dietary)
            summary = f"Replaced dairy ingredients with olive oil, coconut milk, and plant-based swaps."

        elif rtype == "higher_protein":
            boosted = False
            protein_words = ("chicken", "beef", "mutton", "lamb", "turkey", "shrimp", "salmon", "tofu", "paneer", "chickpeas", "lentils", "dal", "eggs")
            new_ings = []
            for line in ingredients:
                if not boosted and any(w in line.lower() for w in protein_words):
                    m_num = re.match(r"^(\d+(?:\.\d+)?)\s+(.*)$", line.strip())
                    if m_num:
                        scaled = round(float(m_num.group(1)) * 1.4, 1)
                        qty_str = str(int(scaled)) if scaled.is_integer() else str(scaled)
                        new_ings.append(f"{qty_str} {m_num.group(2)}")
                    else:
                        new_ings.append(f"{line} (extra 1/2 portion)")
                    boosted = True
                    changes.append("Increased primary protein by ~40%")
                else:
                    new_ings.append(line)
            if not boosted:
                new_ings.append("1 cup cooked chickpeas or 1/2 cup Greek yogurt (protein boost)")
                changes.append("Added 1 cup chickpeas/Greek yogurt")
            ingredients = new_ings
            summary = f"Boosted protein content ({changes[0]})."

        elif rtype == "faster":
            remixed["cooking_time"] = min(25, max(12, int(round(remixed.get("cooking_time", 30) * 0.55))))
            for s in steps:
                dur = int(s.get("duration_seconds") or 0)
                if dur > 420:
                    s["duration_seconds"] = 300
                txt = s.get("text", "")
                txt = re.sub(r"\bmarinate[^.;]*[.;]?\s*", "toss briefly with spices; ", txt, flags=re.I)
                txt = re.sub(r"\bsimmer (?:gently |covered )?until[^.;]*", "simmer briskly over medium-high heat for 5 minutes until tender", txt, flags=re.I)
                s["text"] = txt.strip()
            summary = f"Streamlined for weeknights (~{remixed['cooking_time']} min) using high-heat skillet/pressure shortcuts."

        else:  # spicier
            has_chili = any("chili" in i.lower() or "jalape" in i.lower() or "cayenne" in i.lower() for i in ingredients)
            if has_chili:
                ingredients.append("1 teaspoon crushed red pepper flakes (extra heat)")
            else:
                ingredients.append("2 fresh green chilies or jalapeños, thinly sliced")
                ingredients.append("1/2 teaspoon cayenne or Kashmiri red chili powder")
            if steps:
                steps[-1]["text"] = steps[-1]["text"].rstrip(".") + ", finishing with the extra green chilies and crushed red pepper for bright heat."
            summary = "Turned up the heat with fresh green chilies and crushed chili flakes."

        remixed["title"] = f"{recipe.get('title', 'Dish')} ({labels[rtype]})"
        remixed["ingredients"] = ingredients
        remixed["steps"] = steps
        remixed["remix_label"] = labels[rtype]
        remixed["remix_summary"] = summary
        remixed["is_remixed"] = True
        self._attach_nutrition(remixed)
        return remixed

    @staticmethod
    def _attach_nutrition(recipe_dict: dict) -> None:
        cal = nutrition.calculate_recipe_calories(recipe_dict)
        recipe_dict["nutrition_version"] = cal["nutrition_version"]
        recipe_dict["total_calories"] = cal["total_calories"]
        recipe_dict["per_serving_calories"] = cal["per_serving_calories"]
        recipe_dict["servings_num"] = cal["servings"]
        recipe_dict["total_protein_g"] = cal["total_protein_g"]
        recipe_dict["total_carbs_g"] = cal["total_carbs_g"]
        recipe_dict["total_fat_g"] = cal["total_fat_g"]
        recipe_dict["per_serving_protein_g"] = cal["per_serving_protein_g"]
        recipe_dict["per_serving_carbs_g"] = cal["per_serving_carbs_g"]
        recipe_dict["per_serving_fat_g"] = cal["per_serving_fat_g"]
        recipe_dict["ingredient_calories"] = cal["ingredient_calories"]

    @staticmethod
    def _call_gemini_remix(recipe: dict, rtype: str, label: str, api_key: str) -> dict | None:
        prompt = (
            f"Remix the following recipe into a '{label}' ({rtype}) version. "
            "Return ONLY valid JSON with keys: title (string), description (string), "
            "summary (1 short sentence), ingredients (array of strings with quantities), "
            "steps (array of {step_number, text, duration_seconds}).\n"
            f"Original Title: {recipe.get('title')}\n"
            f"Original Ingredients: {json.dumps(recipe.get('ingredients', []))}\n"
            f"Original Steps: {json.dumps(recipe.get('steps', []))}"
        )
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=20)
            if resp.status_code != 200:
                return None
            raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if not m:
                return None
            parsed = json.loads(m.group(0))
            if not parsed.get("ingredients") or not parsed.get("steps"):
                return None
            return parsed
        except Exception:
            return None

    # ---------------- What's In My Fridge Matcher ----------------
    def match_fridge_ingredients(self, pantry_items: list[str], limit: int = 24) -> list[dict]:
        normalized = []
        for raw in pantry_items:
            t = str(raw).strip().lower()
            if not t:
                continue
            stem = t[:-2] if t.endswith("es") and len(t) > 4 else (t[:-1] if t.endswith("s") and len(t) > 3 else t)
            normalized.append((t, stem))

        if not normalized:
            return []

        trivial_words = {"water", "kosher salt", "sea salt", "salt", "black pepper", "pepper", "ice"}
        scored = []
        for r in self.recipes:
            ings = [i for i in (r.get("ingredients") or []) if i and i.strip()]
            checked = [i for i in ings if i.strip().lower() not in trivial_words]
            if not checked:
                checked = ings
            have_list = []
            missing_list = []
            for ing in checked:
                low = ing.lower()
                if any(tok in low or stem in low for tok, stem in normalized):
                    have_list.append(ing)
                else:
                    missing_list.append(ing)

            if not have_list:
                continue
            pct = round(100 * len(have_list) / max(1, len(checked)))
            scored.append((pct, len(have_list), -len(missing_list), -r.get("cooking_time", 30), r, have_list, missing_list, len(checked)))

        scored.sort(key=lambda x: (x[0], x[1], x[2], x[3]), reverse=True)
        results = []
        for pct, have_cnt, _, _, r, have_list, missing_list, total_cnt in scored[:limit]:
            rec = dict(r)
            rec["match_percent"] = pct
            rec["have_count"] = have_cnt
            rec["total_checked"] = total_cnt
            rec["have_ingredients"] = have_list
            rec["missing_ingredients"] = missing_list
            results.append(rec)
        return results

    # ---------------- AI Weekly Meal Planner ----------------
    def generate_meal_plan(
        self,
        days: int = 5,
        target_calories: int = 2000,
        cuisines: list[str] | None = None,
        dietary: str = "All",
    ) -> dict:
        days = max(1, min(7, int(days or 5)))
        target_calories = max(1000, min(4500, int(target_calories or 2000)))
        preferred_cuisines = {c.strip() for c in (cuisines or []) if c and c.strip() and c != "All"}

        pool = list(self.recipes)
        if dietary and dietary != "All":
            diet_filtered = [r for r in pool if dietary in (r.get("dietary") or [])]
            if len(diet_filtered) >= 12:
                pool = diet_filtered

        if preferred_cuisines:
            c_filtered = [r for r in pool if any(c in preferred_cuisines for c in (r.get("cuisines") or []))]
            if len(c_filtered) >= 9:
                pool = c_filtered

        def _is_breakfast(r: dict) -> bool:
            mt = {m.lower() for m in (r.get("meal_types") or [])}
            title = r.get("title", "").lower()
            cal = r.get("per_serving_calories", 400)
            return "breakfast" in mt or "brunch" in mt or any(k in title for k in ("egg", "pancake", "toast", "oat", "paratha", "halwa", "chai", "frittata", "shakshuka")) or (150 <= cal <= 480)

        breakfast_pool = [r for r in pool if _is_breakfast(r)] or pool
        lunch_pool = [r for r in pool if 280 <= r.get("per_serving_calories", 500) <= 850] or pool
        dinner_pool = [r for r in pool if 350 <= r.get("per_serving_calories", 600) <= 1050] or pool

        used_ids: set[int] = set()
        plan_days = []
        all_ingredients: list[tuple[str, str]] = []

        def _pick(candidates: list[dict], ideal_cal: float) -> dict:
            unused = [r for r in candidates if r["id"] not in used_ids] or candidates
            ranked = sorted(unused, key=lambda r: abs((r.get("per_serving_calories") or 450) - ideal_cal))
            pick_from = ranked[: min(8, len(ranked))]
            choice = pick_from[len(used_ids) % len(pick_from)]
            used_ids.add(choice["id"])
            return choice

        for day_num in range(1, days + 1):
            b = _pick(breakfast_pool, target_calories * 0.25)
            l = _pick(lunch_pool, target_calories * 0.35)
            d = _pick(dinner_pool, max(350, target_calories - (b.get("per_serving_calories", 450) + l.get("per_serving_calories", 650))))

            meals = []
            for slot_name, r in (("Breakfast", b), ("Lunch", l), ("Dinner", d)):
                meals.append(
                    {
                        "slot": slot_name,
                        "id": r["id"],
                        "title": r["title"],
                        "image_url": r.get("image_url", ""),
                        "cuisines": r.get("cuisines", []),
                        "cooking_time": r.get("cooking_time", 30),
                        "per_serving_calories": r.get("per_serving_calories", 0),
                        "per_serving_protein_g": r.get("per_serving_protein_g", 0),
                        "per_serving_carbs_g": r.get("per_serving_carbs_g", 0),
                        "per_serving_fat_g": r.get("per_serving_fat_g", 0),
                    }
                )
                for ing in r.get("ingredients") or []:
                    if ing and ing.strip():
                        all_ingredients.append((ing.strip(), r["title"]))

            plan_days.append(
                {
                    "day": day_num,
                    "label": f"Day {day_num}",
                    "meals": meals,
                    "total_calories": sum(m["per_serving_calories"] for m in meals),
                    "total_protein_g": round(sum(m["per_serving_protein_g"] for m in meals), 1),
                    "total_carbs_g": round(sum(m["per_serving_carbs_g"] for m in meals), 1),
                    "total_fat_g": round(sum(m["per_serving_fat_g"] for m in meals), 1),
                }
            )

        # Aggregate shopping items with aisle grouping
        seen_ing: set[str] = set()
        shopping_items = []
        for ing_text, r_title in all_ingredients:
            key = ing_text.lower()
            if key in seen_ing:
                continue
            seen_ing.add(key)
            shopping_items.append(
                {
                    "item_text": ing_text,
                    "aisle": self.classify_aisle(ing_text),
                    "recipe_title": r_title,
                }
            )

        return {
            "days_list": plan_days,
            "shopping_items": shopping_items,
        }
