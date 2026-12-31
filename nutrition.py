"""
USDA FoodData Central-referenced ingredient calorie & macronutrient calculator.

Parses natural-language recipe ingredient lines (mixed numbers, Unicode fractions,
ranges, compound "plus" expressions, parenthetical package weights like
"1 (10- to 12-ounce) bunch" or "(about 1 pound)", and size modifiers) and maps
them to USDA kcal/100g, protein/carbs/fat per 100g, ingredient-specific
cup/tbsp/tsp densities, and per-piece edible weights.
"""

from __future__ import annotations

import re
from typing import Any

NUTRITION_VERSION = 2

UNICODE_FRACTIONS = {
    "½": 0.5,
    "⅓": 1 / 3,
    "⅔": 2 / 3,
    "¼": 0.25,
    "¾": 0.75,
    "⅕": 0.2,
    "⅖": 0.4,
    "⅗": 0.6,
    "⅘": 0.8,
    "⅙": 1 / 6,
    "⅚": 5 / 6,
    "⅛": 0.125,
    "⅜": 0.375,
    "⅝": 0.625,
    "⅞": 0.875,
}

# Standard weight conversions to grams
WEIGHT_UNITS_G = {
    "g": 1.0,
    "gram": 1.0,
    "grams": 1.0,
    "kg": 1000.0,
    "kilogram": 1000.0,
    "kilograms": 1000.0,
    "oz": 28.3495,
    "ounce": 28.3495,
    "ounces": 28.3495,
    "lb": 453.592,
    "lbs": 453.592,
    "pound": 453.592,
    "pounds": 453.592,
    "mg": 0.001,
}

# Volume units relative to 1 US cup (236.588 ml)
VOLUME_UNITS_CUP = {
    "cup": 1.0,
    "cups": 1.0,
    "c": 1.0,
    "tbsp": 1.0 / 16.0,
    "tablespoon": 1.0 / 16.0,
    "tablespoons": 1.0 / 16.0,
    "tbs": 1.0 / 16.0,
    "tsp": 1.0 / 48.0,
    "teaspoon": 1.0 / 48.0,
    "teaspoons": 1.0 / 48.0,
    "fl oz": 1.0 / 8.0,
    "fluid ounce": 1.0 / 8.0,
    "fluid ounces": 1.0 / 8.0,
    "pint": 2.0,
    "pints": 2.0,
    "pt": 2.0,
    "quart": 4.0,
    "quarts": 4.0,
    "qt": 4.0,
    "gallon": 16.0,
    "gallons": 16.0,
    "gal": 16.0,
    "ml": 1.0 / 236.588,
    "milliliter": 1.0 / 236.588,
    "milliliters": 1.0 / 236.588,
    "l": 1000.0 / 236.588,
    "liter": 1000.0 / 236.588,
    "liters": 1000.0 / 236.588,
    "pinch": 1.0 / 768.0,
    "pinches": 1.0 / 768.0,
    "dash": 1.0 / 384.0,
    "dashes": 1.0 / 384.0,
    "drop": 1.0 / 4730.0,
    "drops": 1.0 / 4730.0,
    "handful": 0.35,
    "handfuls": 0.35,
    "splash": 1.0 / 32.0,
}

COUNT_UNITS = {
    "clove", "cloves", "sprig", "sprigs", "bunch", "bunches", "head", "heads",
    "stalk", "stalks", "rib", "ribs", "slice", "slices", "piece", "pieces",
    "fillet", "fillets", "breast", "breasts", "thigh", "thighs", "wing", "wings",
    "drumstick", "drumsticks", "leg", "legs", "chop", "chops", "steak", "steaks",
    "can", "cans", "jar", "jars", "package", "packages", "pkg", "bag", "bags",
    "box", "boxes", "envelope", "envelopes", "packet", "packets", "sheet", "sheets",
    "strip", "strips", "ear", "ears", "bulb", "bulbs", "wedge", "wedges",
    "cube", "cubes", "stick", "sticks", "loaf", "loaves", "link", "links",
    "patty", "patties", "scallop", "scallops", "shrimp", "leaf", "leaves",
    "floret", "florets", "crown", "crowns", "pod", "pods", "seed", "seeds",
    "rasher", "rashers", "rack", "racks", "whole", "bottle", "bottles",
}

SIZE_MULTIPLIERS = {
    "extra-small": 0.65,
    "small": 0.75,
    "medium": 1.0,
    "medium-large": 1.18,
    "large": 1.35,
    "extra-large": 1.55,
    "jumbo": 1.65,
}

EQUIPMENT_PATTERNS = re.compile(
    r"\b(thermometer|mortar and pestle|spice mill|spice grinder|coffee grinder|"
    r"pressure cooker|instant pot|food processor|immersion blender|stand mixer|"
    r"mandoline|parchment paper|kitchen twine|butcher'?s twine|bamboo skewers|"
    r"wooden skewers|metal skewers|aluminum foil|cheesecloth|pastry brush|"
    r"rolling pin|dutch oven|baking sheet|roasting pan|grill pan|cast-iron|"
    r"wire rack|cooling rack|fine-mesh|strainer|colander|microplane|zester|"
    r"ice cream maker|waffle iron|charcoal|wood chips)\b",
    re.I,
)

# USDA FoodData Central referenced nutrition table:
# (canonical_name, kcal_100g, protein_100g, carbs_100g, fat_100g, g_per_cup, g_per_unit, aliases)
USDA_FOOD_ENTRIES: list[tuple[str, float, float, float, float, float, float, list[str]]] = [
    # --- Zero / near-zero calorie seasonings, water, ice, tea leaves ---
    ("Water / Ice", 0.0, 0.0, 0.0, 0.0, 237.0, 237.0, ["water", "ice water", "boiling water", "warm water", "cold water", "ice cubes", "ice"]),
    ("Salt", 0.0, 0.0, 0.0, 0.0, 292.0, 1.0, ["kosher salt", "sea salt", "flaky sea salt", "table salt", "fine salt", "coarse salt", "black salt", "kala namak", "salt"]),
    ("Tea Leaves / Rose Water / Kewra", 0.0, 0.0, 0.0, 0.0, 240.0, 5.0, ["black tea", "tea leaves", "chai patti", "rose water", "kewra water", "kewra essence"]),
    ("Black / White Pepper", 251.0, 10.4, 64.0, 3.3, 116.0, 0.5, ["freshly ground black pepper", "ground black pepper", "freshly ground pepper", "ground pepper", "black pepper", "white pepper", "peppercorns", "peppercorn", "cracked pepper"]),
    ("Cooking Spray", 800.0, 0.0, 0.0, 89.0, 216.0, 1.0, ["cooking spray", "nonstick spray", "vegetable oil spray"]),

    # --- Stock Carcass / Bones ---
    ("Poultry / Meat Carcass (for stock)", 4.0, 0.5, 0.0, 0.2, 240.0, 200.0, ["turkey carcass", "chicken carcass", "rotisserie chicken carcasses", "carcass", "beef bones", "pork bones", "soup bones"]),

    # --- Oil-packed Seafood ---
    ("Tuna (Oil-Packed / Canned)", 198.0, 29.1, 0.0, 8.2, 150.0, 142.0, ["tuna in olive oil", "tuna packed in olive oil", "tuna packed in oil", "canned tuna", "ahi tuna", "tuna steaks", "tuna"]),
    ("Sardines / Anchovies", 208.0, 24.6, 0.0, 11.5, 150.0, 4.0, ["anchovies in olive oil", "sardines in olive oil", "anchovy fillets", "anchovies", "anchovy", "sardines", "mackerel"]),

    # --- Fats & Oils ---
    ("Ghee / Clarified Butter", 900.0, 0.0, 0.0, 100.0, 205.0, 13.0, ["desi ghee", "clarified butter", "ghee"]),
    ("Olive Oil", 884.0, 0.0, 0.0, 100.0, 216.0, 13.5, ["extra-virgin olive oil", "extra virgin olive oil", "olive oil"]),
    ("Vegetable / Canola / Neutral Oil", 884.0, 0.0, 0.0, 100.0, 218.0, 13.6, ["vegetable oil", "canola oil", "grapeseed oil", "sunflower oil", "safflower oil", "corn oil", "peanut oil", "avocado oil", "mustard oil", "neutral oil", "frying oil", "salad oil"]),
    ("Sesame Oil", 884.0, 0.0, 0.0, 100.0, 218.0, 13.6, ["toasted sesame oil", "sesame oil", "dark sesame oil"]),
    ("Coconut Oil", 892.0, 0.0, 0.0, 99.1, 218.0, 13.6, ["coconut oil", "virgin coconut oil"]),
    ("Chili Oil", 884.0, 0.0, 0.0, 100.0, 218.0, 13.6, ["chili oil", "chile oil", "hot sesame oil"]),
    ("Butter", 717.0, 0.9, 0.1, 81.1, 227.0, 113.4, ["unsalted butter", "salted butter", "brown butter", "butter"]),
    ("Margarine / Shortening", 717.0, 0.2, 0.7, 80.7, 227.0, 113.4, ["margarine", "vegetable shortening", "shortening"]),
    ("Lard / Duck Fat / Bacon Fat", 900.0, 0.0, 0.0, 100.0, 205.0, 12.8, ["lard", "duck fat", "bacon fat", "bacon drippings", "schmaltz", "pork fat"]),
    ("Mayonnaise", 680.0, 1.0, 0.6, 74.9, 220.0, 13.8, ["mayonnaise", "mayo", "aioli"]),

    # --- Dairy & Eggs ---
    ("Khoya / Mawa", 421.0, 14.6, 20.5, 31.2, 200.0, 50.0, ["khoya", "mawa"]),
    ("Whole Milk", 61.0, 3.2, 4.8, 3.3, 244.0, 244.0, ["whole milk", "full-fat milk", "milk"]),
    ("Skim / Low-Fat Milk", 42.0, 3.4, 5.0, 1.0, 245.0, 245.0, ["skim milk", "nonfat milk", "low-fat milk", "2% milk", "1% milk"]),
    ("Buttermilk", 40.0, 3.3, 4.8, 0.9, 245.0, 245.0, ["buttermilk"]),
    ("Evaporated Milk", 134.0, 6.8, 10.0, 7.6, 252.0, 340.0, ["evaporated milk"]),
    ("Sweetened Condensed Milk", 321.0, 7.9, 54.4, 8.7, 306.0, 397.0, ["sweetened condensed milk", "condensed milk"]),
    ("Heavy Cream", 340.0, 2.8, 2.8, 36.1, 238.0, 238.0, ["heavy whipping cream", "heavy cream", "whipping cream", "double cream", "cream"]),
    ("Half-and-Half", 130.0, 3.0, 4.3, 11.5, 242.0, 242.0, ["half-and-half", "half and half", "light cream"]),
    ("Sour Cream / Crème Fraîche", 198.0, 2.4, 4.6, 19.4, 230.0, 230.0, ["sour cream", "crème fraîche", "creme fraiche", "mexican crema", "crema"]),
    ("Greek Yogurt", 73.0, 9.9, 3.9, 1.9, 245.0, 170.0, ["greek yogurt", "strained yogurt", "labneh"]),
    ("Plain Yogurt", 61.0, 3.5, 4.7, 3.3, 245.0, 170.0, ["plain yogurt", "whole-milk yogurt", "low-fat yogurt", "dahi", "yogurt"]),
    ("Cream Cheese", 342.0, 6.2, 4.1, 34.2, 232.0, 227.0, ["cream cheese", "neufchatel", "mascarpone"]),
    ("Ricotta Cheese", 174.0, 11.3, 3.0, 13.0, 246.0, 246.0, ["ricotta cheese", "whole-milk ricotta", "ricotta"]),
    ("Cottage Cheese", 98.0, 11.1, 3.4, 4.3, 226.0, 226.0, ["cottage cheese"]),
    ("Parmesan / Pecorino", 431.0, 38.5, 4.1, 29.0, 100.0, 100.0, ["parmigiano-reggiano", "parmesan cheese", "parmesan", "pecorino romano", "pecorino", "grana padano"]),
    ("Mozzarella", 280.0, 22.2, 2.2, 20.4, 113.0, 227.0, ["fresh mozzarella", "shredded mozzarella", "mozzarella"]),
    ("Feta / Goat Cheese", 264.0, 14.2, 4.1, 21.3, 150.0, 113.0, ["feta cheese", "feta", "goat cheese", "chèvre", "chevre", "queso fresco", "cotija"]),
    ("Cheddar / Monterey Jack / Gruyère / Swiss", 403.0, 24.9, 1.3, 33.1, 113.0, 28.0, ["sharp cheddar", "cheddar cheese", "cheddar", "monterey jack", "pepper jack", "gruyère", "gruyere", "swiss cheese", "emmental", "fontina", "provolone", "gouda", "manchego", "halloumi", "paneer", "shredded cheese", "cheese"]),
    ("Blue Cheese / Gorgonzola", 353.0, 21.4, 2.3, 28.7, 135.0, 113.0, ["blue cheese", "gorgonzola", "roquefort", "stilton"]),
    ("Brie / Camembert", 334.0, 20.8, 0.5, 27.7, 144.0, 227.0, ["brie", "camembert"]),
    ("Large Egg", 143.0, 12.6, 0.7, 9.5, 243.0, 50.0, ["large eggs", "large egg", "eggs", "egg", "beaten egg", "hard-boiled egg"]),
    ("Egg Yolk", 322.0, 15.9, 3.6, 26.5, 243.0, 17.0, ["egg yolks", "egg yolk"]),
    ("Egg White", 52.0, 10.9, 0.7, 0.2, 243.0, 33.0, ["egg whites", "egg white"]),

    # --- Plant Milks & Tofu ---
    ("Coconut Milk (Canned)", 230.0, 2.3, 5.5, 23.8, 240.0, 400.0, ["unsweetened coconut milk", "coconut milk", "coconut cream"]),
    ("Almond / Oat / Soy Milk", 35.0, 1.5, 3.5, 1.6, 240.0, 240.0, ["almond milk", "soy milk", "oat milk", "cashew milk"]),
    ("Tofu", 76.0, 8.1, 1.9, 4.8, 252.0, 397.0, ["extra-firm tofu", "firm tofu", "silken tofu", "soft tofu", "tofu"]),
    ("Tempeh", 192.0, 20.3, 7.6, 10.8, 166.0, 227.0, ["tempeh"]),

    # --- Poultry ---
    ("Chicken Breast", 120.0, 22.5, 0.0, 2.6, 140.0, 174.0, ["boneless, skinless chicken breasts", "boneless skinless chicken breast", "boneless chicken", "chicken breast", "chicken breasts", "chicken cutlets", "chicken tenders"]),
    ("Chicken Thighs / Legs", 177.0, 19.7, 0.0, 10.2, 140.0, 160.0, ["whole chicken legs", "chicken leg quarters", "chicken thighs", "chicken thigh", "chicken drumsticks", "chicken drumstick", "chicken legs", "chicken leg", "chicken wings", "chicken wing"]),
    ("Whole Chicken / Ground Chicken", 165.0, 20.0, 0.0, 9.0, 140.0, 1360.0, ["whole chicken", "rotisserie chicken", "roasting chicken", "ground chicken", "bone-in chicken", "chicken"]),
    ("Turkey", 147.0, 21.8, 0.0, 6.0, 140.0, 170.0, ["ground turkey", "turkey breast", "turkey", "smoked turkey"]),
    ("Duck", 337.0, 19.0, 0.0, 28.4, 140.0, 200.0, ["duck breast", "duck legs", "duck"]),

    # --- Meat & Pork ---
    ("Mutton / Goat Meat", 143.0, 27.1, 0.0, 3.0, 140.0, 170.0, ["mutton", "goat meat", "goat", "lamb shanks", "beef trotters", "paya"]),
    ("Ground Beef", 254.0, 17.2, 0.0, 20.0, 225.0, 113.0, ["ground beef", "lean ground beef", "minced beef", "beef keema", "keema", "qeema"]),
    ("Beef Steak / Roast", 215.0, 26.0, 0.0, 12.0, 140.0, 225.0, ["sirloin", "ribeye", "rib-eye", "flank steak", "skirt steak", "strip steak", "tenderloin", "filet mignon", "beef stew meat", "beef shank", "brisket", "short ribs", "beef roast", "steak", "beef"]),
    ("Pork Tenderloin / Chops", 143.0, 26.2, 0.0, 3.5, 140.0, 170.0, ["pork tenderloin", "pork loin", "pork chops", "pork chop", "pork shoulder", "pork butt", "ground pork", "pork belly", "pork"]),
    ("Bacon / Pancetta", 417.0, 13.7, 1.3, 39.8, 140.0, 28.0, ["thick-cut bacon", "bacon", "pancetta", "guanciale", "prosciutto", "speck"]),
    ("Sausage / Chorizo", 301.0, 14.0, 2.0, 26.0, 150.0, 85.0, ["italian sausage", "sweet italian sausage", "hot italian sausage", "andouille sausage", "chorizo", "kielbasa", "bratwurst", "sausage", "sausages"]),
    ("Ham", 145.0, 20.9, 1.5, 5.5, 140.0, 28.0, ["deli ham", "smoked ham", "cooked ham", "country ham", "ham"]),
    ("Lamb", 258.0, 25.6, 0.0, 16.5, 140.0, 170.0, ["ground lamb", "lamb chops", "lamb shoulder", "leg of lamb", "rack of lamb", "lamb"]),
    ("Veal", 172.0, 24.0, 0.0, 7.6, 140.0, 170.0, ["veal cutlets", "ground veal", "veal"]),

    # --- Seafood ---
    ("Shrimp / Prawns", 85.0, 20.1, 0.0, 0.5, 145.0, 15.0, ["medium uncooked shrimp", "large shrimp", "shrimp", "prawns", "langoustines"]),
    ("Salmon", 208.0, 20.4, 0.0, 13.4, 150.0, 170.0, ["salmon fillet", "salmon fillets", "smoked salmon", "salmon"]),
    ("White Fish (Cod / Halibut / Tilapia / Sea Bass)", 96.0, 20.1, 0.0, 1.3, 150.0, 170.0, ["cod", "halibut", "tilapia", "sea bass", "snapper", "trout", "haddock", "flounder", "sole", "mahi-mahi", "catfish", "monkfish", "swordfish", "fish fillets", "white fish"]),
    ("Scallops", 69.0, 12.1, 3.2, 0.5, 150.0, 25.0, ["sea scallops", "bay scallops", "scallops"]),
    ("Crab / Lobster", 89.0, 19.0, 0.0, 0.9, 135.0, 150.0, ["lump crabmeat", "crabmeat", "crab", "lobster tail", "lobster"]),
    ("Mussels / Clams / Oysters / Squid", 86.0, 14.7, 3.1, 1.4, 150.0, 25.0, ["mussels", "clams", "oysters", "calamari", "squid", "octopus"]),

    # --- Grains, Pasta, Bread & Flour ---
    ("Besan / Chickpea Flour", 387.0, 22.4, 57.8, 6.7, 92.0, 92.0, ["besan", "gram flour", "chickpea flour"]),
    ("Whole Wheat Atta Flour", 340.0, 13.2, 72.0, 2.5, 120.0, 120.0, ["whole wheat atta", "chapati flour", "atta"]),
    ("Semolina / Suji", 360.0, 12.7, 72.8, 1.1, 167.0, 167.0, ["suji", "sooji", "semolina"]),
    ("All-Purpose / Whole Wheat Flour", 364.0, 10.3, 76.3, 1.0, 125.0, 125.0, ["all-purpose flour", "unbleached all-purpose flour", "bread flour", "cake flour", "whole wheat flour", "whole-wheat flour", "pastry flour", "self-rising flour", "00 flour", "flour"]),
    ("Almond Flour", 579.0, 21.2, 21.6, 49.9, 112.0, 112.0, ["almond flour", "almond meal"]),
    ("Cornmeal / Polenta / Masa", 370.0, 8.1, 79.5, 1.8, 157.0, 157.0, ["cornmeal", "polenta", "grits", "masa harina", "corn flour"]),
    ("Cornstarch / Arrowroot / Tapioca", 381.0, 0.3, 91.3, 0.1, 128.0, 8.0, ["cornstarch", "arrowroot", "tapioca starch", "potato starch"]),
    ("Pasta / Noodles (Dry)", 371.0, 13.0, 74.7, 1.5, 105.0, 56.0, ["whole grain penne", "penne", "spaghetti", "linguine", "fettuccine", "rigatoni", "fusilli", "farfalle", "macaroni", "orzo", "lasagna noodles", "egg noodles", "rice noodles", "soba noodles", "udon noodles", "ramen noodles", "vermicelli", "angel hair", "tagliatelle", "pappardelle", "gnocchi", "pasta", "noodles"]),
    ("Rice (Dry White / Brown / Arborio / Basmati)", 365.0, 7.1, 80.0, 0.7, 195.0, 195.0, ["short-grain white or sushi rice", "sushi rice", "arborio rice", "basmati rice", "jasmine rice", "long-grain white rice", "white rice", "brown rice", "wild rice", "risotto rice", "rice"]),
    ("Cooked Rice", 130.0, 2.7, 28.2, 0.3, 158.0, 158.0, ["cooked rice", "cooked white rice", "cooked brown rice", "leftover rice"]),
    ("Quinoa (Dry)", 368.0, 14.1, 64.2, 6.1, 170.0, 170.0, ["quinoa"]),
    ("Couscous / Bulgur / Farro / Barley", 356.0, 12.0, 73.0, 1.5, 173.0, 173.0, ["couscous", "israeli couscous", "bulgur", "farro", "barley", "pearl barley", "millet", "freekeh", "wheat berries"]),
    ("Rolled Oats / Oatmeal", 389.0, 16.9, 66.3, 6.9, 81.0, 81.0, ["rolled oats", "old-fashioned oats", "quick oats", "steel-cut oats", "oats"]),
    ("Breadcrumbs / Panko", 395.0, 13.3, 72.0, 5.3, 108.0, 108.0, ["panko breadcrumbs", "panko", "breadcrumbs", "bread crumbs"]),
    ("Bread / Baguette / Brioche / Ciabatta", 265.0, 9.0, 49.0, 3.2, 60.0, 28.0, ["sourdough bread", "french bread", "baguette", "ciabatta", "brioche", "challah", "white bread", "whole wheat bread", "country bread", "sandwich bread", "toast", "bread", "rolls", "buns", "english muffin", "croissant"]),
    ("Pita / Naan / Flatbread / Roti", 275.0, 9.1, 55.0, 2.2, 60.0, 60.0, ["pita bread", "pita", "naan", "flatbread", "lavash", "roti", "chapati", "puri"]),
    ("Tortillas", 237.0, 5.7, 46.0, 2.9, 60.0, 45.0, ["corn tortillas", "flour tortillas", "tortillas", "tortilla"]),
    ("Rice Paper / Wonton / Dumpling Wrappers", 295.0, 7.0, 64.0, 1.0, 100.0, 9.0, ["rice-paper rounds", "rice paper", "wonton wrappers", "dumpling wrappers", "egg roll wrappers", "spring roll wrappers", "gyoza wrappers", "samosa wrappers"]),
    ("Pie Crust / Puff Pastry / Phyllo", 450.0, 6.0, 45.0, 28.0, 120.0, 227.0, ["puff pastry", "pastry dough", "pie crust", "pie dough", "phyllo dough", "filo", "pizza dough"]),

    # --- Beans, Lentils & Legumes ---
    ("Chana / Moong / Masoor / Urad Dal (Dry)", 352.0, 24.0, 60.1, 1.5, 192.0, 192.0, ["chana dal", "moong dal", "masoor dal", "urad dal", "daal mash", "mash dal", "split chickpeas", "yellow lentils", "red lentils", "green lentils", "brown lentils", "french lentils", "lentils"]),
    ("Chickpeas / Garbanzo (Cooked / Canned)", 164.0, 8.9, 27.4, 2.6, 164.0, 425.0, ["chickpeas", "garbanzo beans", "kabuli chana", "white chickpeas"]),
    ("Black / Kidney / Pinto / Cannellini Beans (Cooked/Canned)", 127.0, 8.7, 22.8, 0.5, 177.0, 425.0, ["black beans", "kidney beans", "pinto beans", "cannellini beans", "white beans", "navy beans", "great northern beans", "butter beans", "fava beans", "refried beans", "black bean spread", "beans"]),
    ("Dried Beans / Split Peas", 341.0, 23.0, 60.0, 1.2, 195.0, 195.0, ["dried beans", "split peas", "black-eyed peas"]),
    ("Edamame", 121.0, 11.9, 8.9, 5.2, 155.0, 155.0, ["edamame"]),
    ("Hummus", 166.0, 7.9, 14.3, 9.6, 246.0, 246.0, ["hummus"]),

    # --- Vegetables ---
    ("Onion / Red Onion / Yellow Onion", 40.0, 1.1, 9.3, 0.1, 160.0, 110.0, ["red onion", "yellow onion", "white onion", "sweet onion", "vidalia onion", "pearl onions", "onions", "onion"]),
    ("Shallot", 72.0, 2.5, 16.8, 0.1, 160.0, 30.0, ["shallots", "shallot"]),
    ("Scallions / Green Onions", 32.0, 1.8, 7.3, 0.2, 100.0, 15.0, ["scallions", "scallion", "green onions", "green onion", "spring onions"]),
    ("Leek", 61.0, 1.5, 14.2, 0.3, 89.0, 89.0, ["leeks", "leek"]),
    ("Garlic", 149.0, 6.4, 33.1, 0.5, 136.0, 3.0, ["garlic cloves", "garlic clove", "garlic paste", "garlic"]),
    ("Ginger", 80.0, 1.8, 17.8, 0.8, 96.0, 24.0, ["fresh ginger", "gingerroot", "ginger paste", "ginger"]),
    ("Tomatoes / Cherry Tomatoes", 18.0, 0.9, 3.9, 0.2, 160.0, 123.0, ["cherry tomatoes", "grape tomatoes", "plum tomatoes", "roma tomatoes", "heirloom tomatoes", "beefsteak tomatoes", "vine-ripened tomatoes", "tomatoes", "tomato"]),
    ("Canned Diced / Crushed / Whole Tomatoes", 32.0, 1.6, 7.3, 0.3, 245.0, 411.0, ["diced tomatoes", "crushed tomatoes", "whole peeled tomatoes", "stewed tomatoes", "fire-roasted tomatoes", "san marzano tomatoes", "passata", "tomato puree"]),
    ("Tomato Paste", 82.0, 4.3, 18.9, 0.5, 262.0, 16.0, ["tomato paste"]),
    ("Tomato / Marinara Sauce", 55.0, 1.6, 8.2, 1.9, 245.0, 425.0, ["marinara sauce", "tomato sauce", "pasta sauce"]),
    ("Sun-Dried Tomatoes", 258.0, 14.1, 55.8, 3.0, 54.0, 2.0, ["sun-dried tomatoes", "sundried tomatoes"]),
    ("Bell Pepper", 26.0, 1.0, 6.0, 0.3, 149.0, 119.0, ["red bell pepper", "green bell pepper", "yellow bell pepper", "orange bell pepper", "bell peppers", "bell pepper", "sweet pepper"]),
    ("Chili Peppers / Jalapeño / Serrano / Green Chili", 40.0, 1.9, 8.8, 0.4, 150.0, 18.0, ["jalapeño", "jalapeno", "serrano", "habanero", "poblano", "anaheim", "fresno", "thai chili", "chile pepper", "chili pepper", "green chiles", "green chilies", "green chili", "green chillies"]),
    ("Carrot", 41.0, 0.9, 9.6, 0.2, 128.0, 61.0, ["carrots", "carrot", "baby carrots"]),
    ("Celery", 16.0, 0.7, 3.0, 0.2, 101.0, 40.0, ["celery stalks", "celery stalk", "celery ribs", "celery"]),
    ("Potato", 77.0, 2.0, 17.5, 0.1, 150.0, 173.0, ["russet potatoes", "yukon gold potatoes", "red potatoes", "fingerling potatoes", "baby potatoes", "new potatoes", "potatoes", "potato"]),
    ("Sweet Potato / Yam", 86.0, 1.6, 20.1, 0.1, 133.0, 130.0, ["sweet potatoes", "sweet potato", "yams", "yam"]),
    ("Spinach", 23.0, 2.9, 3.6, 0.4, 30.0, 283.0, ["baby spinach", "flat-leaf spinach", "spinach"]),
    ("Kale / Collard Greens / Swiss Chard / Arugula", 35.0, 2.9, 5.6, 0.6, 67.0, 227.0, ["kale", "lacinato kale", "collard greens", "swiss chard", "chard", "arugula", "watercress", "mustard greens", "bok choy", "escarole", "radicchio"]),
    ("Lettuce / Romaine / Mixed Greens", 15.0, 1.4, 2.9, 0.2, 47.0, 200.0, ["romaine", "iceberg lettuce", "butter lettuce", "bibb lettuce", "mixed greens", "spring mix", "lettuce"]),
    ("Cabbage / Napa Cabbage", 25.0, 1.3, 5.8, 0.1, 89.0, 900.0, ["red cabbage", "green cabbage", "napa cabbage", "savoy cabbage", "cabbage"]),
    ("Kimchi", 15.0, 1.1, 2.4, 0.5, 150.0, 150.0, ["kimchi"]),
    ("Broccoli / Broccolini", 34.0, 2.8, 6.6, 0.4, 91.0, 150.0, ["broccoli florets", "broccoli", "broccolini", "rapini", "broccoli rabe"]),
    ("Cauliflower", 25.0, 1.9, 5.0, 0.3, 107.0, 575.0, ["cauliflower"]),
    ("Brussels Sprouts", 43.0, 3.4, 9.0, 0.3, 88.0, 19.0, ["brussels sprouts", "brussel sprouts"]),
    ("Asparagus", 20.0, 2.2, 3.9, 0.1, 134.0, 16.0, ["asparagus"]),
    ("Green Beans / Haricots Verts", 31.0, 1.8, 7.0, 0.2, 100.0, 5.5, ["green beans", "string beans", "haricots verts", "snap peas", "snow peas"]),
    ("Green Peas", 81.0, 5.4, 14.5, 0.4, 145.0, 145.0, ["green peas", "frozen peas", "sweet peas", "english peas", "peas"]),
    ("Zucchini / Yellow Squash", 17.0, 1.2, 3.1, 0.3, 124.0, 196.0, ["zucchini", "yellow squash", "summer squash", "courgette"]),
    ("Butternut / Acorn / Winter Squash / Pumpkin", 45.0, 1.0, 11.7, 0.1, 140.0, 900.0, ["butternut squash", "acorn squash", "spaghetti squash", "kabocha", "delicata", "pumpkin puree", "pumpkin"]),
    ("Eggplant", 25.0, 1.0, 5.9, 0.2, 82.0, 458.0, ["eggplant", "japanese eggplant", "aubergine"]),
    ("Mushrooms", 22.0, 3.1, 3.3, 0.3, 70.0, 18.0, ["cremini mushrooms", "button mushrooms", "portobello", "shiitake", "oyster mushrooms", "chanterelles", "porcini", "mushrooms", "mushroom"]),
    ("Corn Kernels", 86.0, 3.3, 18.7, 1.4, 154.0, 90.0, ["sweet corn", "corn kernels", "frozen corn", "canned corn", "corn on the cob", "ears of corn", "corn"]),
    ("Cucumber", 15.0, 0.7, 3.6, 0.1, 104.0, 301.0, ["english cucumber", "persian cucumber", "cucumbers", "cucumber"]),
    ("Avocado", 160.0, 2.0, 8.5, 14.7, 150.0, 150.0, ["avocados", "avocado"]),
    ("Beet / Radish / Turnip / Parsnip", 43.0, 1.6, 9.6, 0.2, 136.0, 82.0, ["beets", "beet", "radishes", "radish", "daikon", "turnips", "turnip", "parsnips", "parsnip", "rutabaga", "celeriac"]),
    ("Fennel", 31.0, 1.2, 7.3, 0.2, 87.0, 234.0, ["fennel bulb", "fennel"]),
    ("Artichoke Hearts", 47.0, 3.3, 10.5, 0.2, 168.0, 40.0, ["artichoke hearts", "artichokes", "artichoke"]),
    ("Olives", 115.0, 0.8, 6.3, 10.7, 135.0, 4.0, ["kalamata olives", "black olives", "green olives", "castelvetrano olives", "olives"]),
    ("Capers", 23.0, 2.4, 4.9, 0.9, 138.0, 8.6, ["capers"]),
    ("Bean Sprouts / Alfalfa Sprouts", 30.0, 3.0, 5.9, 0.2, 104.0, 104.0, ["soybean or mung-bean sprouts", "mung-bean sprouts", "bean sprouts", "sprouts"]),
    ("Fiddlehead Ferns", 34.0, 4.6, 5.5, 0.4, 110.0, 110.0, ["fiddlehead fern", "fiddlehead"]),
    ("Okra", 33.0, 1.9, 7.5, 0.2, 100.0, 12.0, ["okra", "bhindi"]),

    # --- Fresh Herbs ---
    ("Fresh Herbs (Parsley / Cilantro / Basil / Mint / Dill)", 36.0, 3.0, 6.3, 0.6, 40.0, 1.0, ["flat-leaf parsley", "italian parsley", "parsley", "cilantro", "coriander leaves", "fresh coriander", "fresh basil", "basil", "fresh mint", "mint", "fresh dill", "dill", "chives", "tarragon", "chervil", "oregano", "thyme", "rosemary", "sage", "marjoram", "bay leaf", "bay leaves", "curry leaves", "lemongrass"]),

    # --- Fruits & Tangy Pastes ---
    ("Tamarind Paste / Pulp", 239.0, 2.8, 62.5, 0.6, 260.0, 16.0, ["tamarind paste", "tamarind pulp", "tamarind", "imli"]),
    ("Lemon / Lime (Juice & Whole)", 29.0, 1.1, 9.3, 0.3, 244.0, 45.0, ["lemon juice", "fresh lemon juice", "lime juice", "fresh lime juice", "lemon zest", "lime zest", "lemons", "lemon", "limes", "lime"]),
    ("Orange / Grapefruit / Tangerine", 47.0, 0.9, 11.8, 0.1, 248.0, 131.0, ["orange juice", "orange zest", "blood orange", "oranges", "orange", "grapefruit", "tangerine", "clementine", "mandarin"]),
    ("Apple", 52.0, 0.3, 13.8, 0.2, 125.0, 182.0, ["granny smith", "honeycrisp", "apples", "apple"]),
    ("Pear", 57.0, 0.4, 15.2, 0.1, 140.0, 178.0, ["pears", "pear"]),
    ("Banana", 89.0, 1.1, 22.8, 0.3, 150.0, 118.0, ["bananas", "banana", "plantain"]),
    ("Berries (Strawberries / Blueberries / Raspberries / Blackberries)", 43.0, 0.9, 10.5, 0.4, 148.0, 12.0, ["strawberries", "blueberries", "raspberries", "blackberries", "cranberries", "berries"]),
    ("Mango / Pineapple / Papaya / Peach / Plum", 55.0, 0.7, 14.0, 0.2, 165.0, 150.0, ["mango", "pineapple", "papaya", "peaches", "peach", "nectarine", "plums", "plum", "apricots", "apricot", "cherries", "cherry", "figs", "fig", "pomegranate"]),
    ("Dried Plums / Aloo Bukhara", 240.0, 2.2, 64.0, 0.4, 174.0, 10.0, ["aloo bukhara", "dried plums", "prunes"]),
    ("Raisins / Dried Cranberries / Dates", 299.0, 3.1, 79.2, 0.5, 145.0, 24.0, ["raisins", "golden raisins", "currants", "dried cranberries", "dried cherries", "dried apricots", "dates", "medjool dates", "dried figs"]),
    ("Shredded Coconut", 660.0, 6.9, 23.7, 64.5, 85.0, 85.0, ["shredded coconut", "flaked coconut", "desiccated coconut"]),

    # --- Nuts & Seeds ---
    ("Almonds", 579.0, 21.2, 21.6, 49.9, 143.0, 1.2, ["sliced almonds", "slivered almonds", "almonds", "almond"]),
    ("Walnuts", 654.0, 15.2, 13.7, 65.2, 117.0, 4.0, ["walnuts", "walnut"]),
    ("Pecans", 691.0, 9.2, 13.9, 72.0, 109.0, 4.0, ["pecans", "pecan"]),
    ("Pine Nuts", 673.0, 13.7, 13.1, 68.4, 135.0, 135.0, ["pine nuts", "pignoli"]),
    ("Cashews", 553.0, 18.2, 30.2, 43.9, 137.0, 1.5, ["cashews", "cashew"]),
    ("Peanuts", 567.0, 25.8, 16.1, 49.2, 146.0, 1.0, ["peanuts", "roasted peanuts"]),
    ("Pistachios / Hazelnuts / Macadamia", 600.0, 18.0, 24.0, 50.0, 130.0, 1.5, ["pistachios", "pistachio", "hazelnuts", "filberts", "macadamia", "pecan halves", "mixed nuts"]),
    ("Peanut Butter / Almond Butter / Tahini", 595.0, 22.0, 20.0, 51.0, 258.0, 16.0, ["peanut butter", "almond butter", "cashew butter", "tahini", "sesame paste"]),
    ("Sesame Seeds / Pumpkin Seeds / Sunflower Seeds / Chia / Flax", 560.0, 19.0, 24.0, 46.0, 140.0, 9.0, ["sesame seeds", "toasted sesame seeds", "pepitas", "pumpkin seeds", "sunflower seeds", "chia seeds", "flaxseed", "flax seeds", "poppy seeds"]),

    # --- Sweeteners & Baking ---
    ("Jaggery / Gur", 383.0, 0.4, 98.0, 0.1, 200.0, 15.0, ["jaggery", "gur"]),
    ("Granulated / Cane Sugar", 387.0, 0.0, 100.0, 0.0, 200.0, 12.5, ["granulated sugar", "white sugar", "cane sugar", "superfine sugar", "sugar"]),
    ("Brown Sugar", 380.0, 0.1, 98.1, 0.0, 220.0, 13.8, ["dark brown sugar", "light brown sugar", "brown sugar", "muscovado"]),
    ("Powdered / Confectioners' Sugar", 389.0, 0.0, 99.8, 0.0, 120.0, 7.5, ["powdered sugar", "confectioners' sugar", "confectioners sugar", "icing sugar"]),
    ("Honey / Maple Syrup / Agave / Molasses", 304.0, 0.3, 82.4, 0.0, 330.0, 21.0, ["honey", "maple syrup", "pure maple syrup", "agave", "corn syrup", "molasses", "golden syrup"]),
    ("Chocolate / Chocolate Chips", 546.0, 4.9, 61.0, 31.3, 170.0, 28.0, ["bittersweet chocolate", "semisweet chocolate", "dark chocolate", "milk chocolate", "white chocolate", "chocolate chips", "chocolate"]),
    ("Cocoa Powder", 228.0, 19.6, 57.9, 13.7, 86.0, 5.4, ["unsweetened cocoa powder", "dutch-process cocoa", "cocoa powder"]),
    ("Jam / Marmalade / Preserves", 278.0, 0.4, 68.9, 0.1, 320.0, 20.0, ["jam", "jelly", "marmalade", "preserves", "apricot jam", "strawberry jam"]),
    ("Vanilla / Almond Extract", 288.0, 0.1, 12.7, 0.1, 208.0, 4.2, ["vanilla extract", "pure vanilla extract", "almond extract", "vanilla bean paste", "vanilla bean", "vanilla"]),
    ("Gelatin", 335.0, 85.6, 0.0, 0.1, 150.0, 7.0, ["unflavored gelatin", "gelatin"]),
    ("Baking Powder / Baking Soda / Yeast", 53.0, 4.0, 24.0, 0.5, 220.0, 4.6, ["baking powder", "baking soda", "active dry yeast", "instant yeast", "yeast"]),

    # --- Broths, Stocks, Condiments & Sauces ---
    ("Chicken / Beef / Vegetable Broth / Stock", 15.0, 1.5, 1.0, 0.5, 240.0, 240.0, ["chicken broth", "chicken stock", "beef broth", "beef stock", "vegetable broth", "vegetable stock", "clam juice", "dashi", "fish stock", "broth", "stock"]),
    ("Soy Sauce / Tamari / Fish Sauce", 53.0, 8.1, 4.9, 0.6, 255.0, 16.0, ["soy sauce", "low-sodium soy sauce", "tamari", "fish sauce", "worcestershire sauce", "worcestershire", "maggi"]),
    ("Oyster / Hoisin / Teriyaki Sauce", 150.0, 2.0, 32.0, 1.0, 270.0, 18.0, ["oyster sauce", "hoisin sauce", "teriyaki sauce", "barbecue sauce", "bbq sauce"]),
    ("Vinegar (Balsamic / Red Wine / Rice / Apple Cider)", 21.0, 0.0, 0.9, 0.0, 240.0, 15.0, ["balsamic vinegar", "red wine vinegar", "white wine vinegar", "apple cider vinegar", "cider vinegar", "rice vinegar", "sherry vinegar", "champagne vinegar", "distilled white vinegar", "vinegar"]),
    ("Mustard (Dijon / Whole-Grain / Yellow)", 66.0, 4.4, 5.3, 3.3, 250.0, 15.0, ["dijon mustard", "whole-grain mustard", "yellow mustard", "spicy brown mustard", "mustard"]),
    ("Hot Sauce / Sriracha / Harissa / Gochujang", 90.0, 2.0, 18.0, 1.0, 250.0, 15.0, ["hot sauce", "sriracha", "tabasco", "sambal oelek", "gochujang", "harissa", "chili paste", "curry paste", "miso", "white miso", "red miso", "ketchup"]),
    ("Pesto", 450.0, 5.0, 6.0, 45.0, 240.0, 15.0, ["basil pesto", "pesto"]),

    # --- Wine, Beer & Spirits (cooking) ---
    ("Wine / Sherry / Sake / Mirin", 85.0, 0.1, 2.6, 0.0, 236.0, 15.0, ["dry white wine", "white wine", "red wine", "dry red wine", "marsala", "sherry", "dry sherry", "shaoxing wine", "sake", "mirin", "vermouth"]),
    ("Beer / Cider", 43.0, 0.5, 3.6, 0.0, 236.0, 355.0, ["beer", "lager", "stout", "ale", "hard cider", "apple cider"]),
    ("Spirits (Rum / Bourbon / Brandy / Vodka / Tequila)", 231.0, 0.0, 0.0, 0.0, 222.0, 14.0, ["bourbon", "whiskey", "rum", "dark rum", "brandy", "cognac", "vodka", "tequila", "gin", "grand marnier", "amaretto"]),

    # --- Dry Spices & Seasonings (including Pakistani Spice Blends) ---
    ("Pakistani & Dry Spice Blends", 280.0, 11.0, 55.0, 10.0, 110.0, 3.0, [
        "biryani masala", "nihari masala", "karahi masala", "chaat masala", "garam masala",
        "kasuri methi", "dried fenugreek", "black cardamom", "green cardamom",
        "red chili powder", "kashmiri chili", "amchur", "carom seeds", "ajwain",
        "nigella seeds", "kalonji", "paprika", "smoked paprika", "cumin", "ground cumin",
        "cumin seeds", "coriander", "ground coriander", "coriander seeds", "turmeric",
        "cinnamon", "cinnamon stick", "nutmeg", "whole clove", "whole cloves", "cloves",
        "allspice", "cardamom", "ginger powder", "ground ginger", "garlic powder",
        "onion powder", "chili powder", "cayenne", "red-pepper flakes", "red pepper flakes",
        "crushed red pepper", "italian seasoning", "herbes de provence", "curry powder",
        "five-spice", "chinese five-spice", "za'atar", "sumac", "dried oregano",
        "dried thyme", "dried basil", "dried rosemary", "dried sage", "fennel seeds",
        "mustard seeds", "celery salt", "caraway seeds", "saffron", "star anise", "anise",
        "taco seasoning", "old bay",
    ]),
]

# Precompile alias regexes once at module load for fast (<0.5s for 16k lines) lookup
_ALIAS_LOOKUP: list[tuple[re.Pattern[str], str, float, float, float, float, float, float]] = []
_tmp_aliases: list[tuple[str, str, float, float, float, float, float, float]] = []
for _name, _kcal, _p, _c, _f, _g_cup, _g_unit, _aliases in USDA_FOOD_ENTRIES:
    for _alias in _aliases:
        _tmp_aliases.append((_alias.lower(), _name, _kcal, _p, _c, _f, _g_cup, _g_unit))
_tmp_aliases.sort(key=lambda x: len(x[0]), reverse=True)
for _alias, _name, _kcal, _p, _c, _f, _g_cup, _g_unit in _tmp_aliases:
    _pat = re.compile(r"(?<![a-z])" + re.escape(_alias) + r"(?![a-z])")
    _ALIAS_LOOKUP.append((_pat, _name, _kcal, _p, _c, _f, _g_cup, _g_unit))

# Precompile unit/number patterns
_ALL_UNITS = sorted(
    list(WEIGHT_UNITS_G.keys()) + list(VOLUME_UNITS_CUP.keys()) + list(COUNT_UNITS),
    key=len,
    reverse=True,
)
_UNIT_REGEX = "|".join(re.escape(u) for u in _ALL_UNITS)
_NUM_PAT = r"(?:[\d]+(?:\s+[\d]+/[\d]+|\s*[½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]|\.\d+|/[\d]+)?|[½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞])"
_RANGE_PAT = rf"({_NUM_PAT}(?:\s*(?:-|–|—|to)\s*{_NUM_PAT})?)"
_PAREN_WEIGHT_RE = re.compile(
    r"^([\d\s./½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞-]+(?:\s*to\s*[\d\s./½⅓⅔¼¾⅛⅜⅝⅞]+)?)\s*-?\s*"
    r"(g|grams?|kg|oz|ounces?|lb|lbs|pounds?|ml|liters?|l|cups?|tbsp|tablespoons?|tsp|teaspoons?|pints?|quarts?)\b"
)
_LEADING_SEG_RE = re.compile(rf"^{_RANGE_PAT}[\s-]*(?:({_UNIT_REGEX})\b)?\s*(.*)$", re.I)
_PLUS_SEG_RE = re.compile(rf"^(?:plus|\+)\s+{_RANGE_PAT}[\s-]*(?:({_UNIT_REGEX})\b)?\s*(.*)$", re.I)
_SIZE_RES = [(sz, mult, re.compile(rf"\b{re.escape(sz)}\b")) for sz, mult in SIZE_MULTIPLIERS.items()]


def parse_servings(servings_val: Any) -> int:
    """Extract numeric serving count from int or string like '4 servings' or '4-6 servings'."""
    if isinstance(servings_val, (int, float)) and servings_val > 0:
        return max(1, int(round(servings_val)))
    if isinstance(servings_val, str):
        m = re.search(r"(\d+)\s*(?:-|to)?\s*(\d+)?", servings_val)
        if m:
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            return max(1, round((a + b) / 2))
    return 4


def _parse_single_number(s: str) -> float | None:
    s = s.strip()
    if not s:
        return None
    parts = s.split()
    total = 0.0
    for p in parts:
        if "/" in p:
            num, den = p.split("/", 1)
            try:
                total += float(num) / float(den)
            except (ValueError, ZeroDivisionError):
                return None
        else:
            try:
                total += float(p)
            except ValueError:
                return None
    return total


def _parse_number_token(token: str) -> float | None:
    """Parse '1 1/4', '1/2', '½', '1 ½', '2.5', '10- to 12' -> float."""
    s = token.strip()
    if not s:
        return None
    for uf, val in UNICODE_FRACTIONS.items():
        s = s.replace(uf, f" {val}")
    s = re.sub(r"\s+", " ", s).strip()

    range_m = re.match(r"^([\d\s./]+?)\s*(?:-|–|—|to|-?\s*to)\s*([\d\s./]+)$", s, re.I)
    if range_m:
        a = _parse_single_number(range_m.group(1))
        b = _parse_single_number(range_m.group(2))
        if a is not None and b is not None:
            return (a + b) / 2.0
    return _parse_single_number(s)


def match_usda_food(ingredient_text: str) -> tuple[str, float, float, float, float, float, float]:
    """Match an ingredient string to (canonical_name, kcal_100g, protein_100g, carbs_100g, fat_100g, g_per_cup, g_per_unit)."""
    lower = ingredient_text.lower()
    for pat, name, kcal, p, c, f, g_cup, g_unit in _ALIAS_LOOKUP:
        if pat.search(lower):
            return name, kcal, p, c, f, g_cup, g_unit
    return "Other Ingredient (estimated)", 110.0, 3.0, 16.0, 3.0, 150.0, 50.0


def _extract_qty_unit_segments(text: str) -> tuple[list[tuple[float, str | None]], str]:
    """
    Parse leading quantity+unit (including compound '1/4 cup plus 2 teaspoons'
    and parenthetical weights like '1 (10- to 12-ounce) bunch' or '(about 1 pound)').
    """
    clean = text.strip()
    lower = clean.lower()

    paren_qty_unit: tuple[float, str] | None = None
    for pm in re.finditer(r"\(([^)]+)\)", lower):
        inner = pm.group(1).strip()
        inner = re.sub(r"^(about|approx\.?|approximately)\s+", "", inner)
        m_pw = _PAREN_WEIGHT_RE.match(inner)
        if m_pw:
            pq = _parse_number_token(m_pw.group(1))
            pu = m_pw.group(2).lower()
            if pq is not None:
                paren_qty_unit = (pq, pu)
                break

    no_paren = re.sub(r"\([^)]*\)", " ", clean)
    no_paren = re.sub(r"\s+", " ", no_paren).strip()

    segments: list[tuple[float, str | None]] = []
    rest = no_paren

    m1 = _LEADING_SEG_RE.match(rest)
    if m1:
        q1 = _parse_number_token(m1.group(1))
        u1 = m1.group(2).lower() if m1.group(2) else None
        rest = m1.group(3).strip()
        if q1 is not None:
            if paren_qty_unit and (u1 in COUNT_UNITS or u1 is None):
                pq, pu = paren_qty_unit
                is_container = u1 in (
                    "can", "cans", "jar", "jars", "package", "packages", "pkg",
                    "bag", "bags", "box", "boxes", "bottle", "bottles", "bunch",
                    "bunches", "envelope", "envelopes", "packet", "packets",
                )
                if is_container and "about" not in lower and "approx" not in lower:
                    segments.append((q1 * pq, pu))
                else:
                    segments.append((pq, pu))
            else:
                segments.append((q1, u1))

            m_plus = _PLUS_SEG_RE.match(rest)
            if m_plus:
                q2 = _parse_number_token(m_plus.group(1))
                u2 = m_plus.group(2).lower() if m_plus.group(2) else None
                rest = m_plus.group(3).strip()
                if q2 is not None:
                    segments.append((q2, u2))
    elif paren_qty_unit:
        segments.append(paren_qty_unit)

    return segments, rest


def calculate_ingredient_calories(ingredient_text: str) -> dict[str, Any]:
    """Calculate accurate weight (grams), calories (kcal), and macros (protein/carbs/fat) for one ingredient line."""
    raw = (ingredient_text or "").strip()
    if not raw:
        return {
            "ingredient": raw,
            "matched_food": "Empty",
            "grams": 0.0,
            "calories": 0,
            "protein_g": 0.0,
            "carbs_g": 0.0,
            "fat_g": 0.0,
            "note": "",
        }

    lower = raw.lower()
    if EQUIPMENT_PATTERNS.search(lower):
        return {
            "ingredient": raw,
            "matched_food": "Equipment / Non-food",
            "grams": 0.0,
            "calories": 0,
            "protein_g": 0.0,
            "carbs_g": 0.0,
            "fat_g": 0.0,
            "note": "equipment (0 kcal)",
        }

    primary_for_match = raw
    m_concat = re.match(r"^(.+?)\s+\d+(?:\s+\d+/\d+)?\s+(?:tablespoons?|tbsp|teaspoons?|tsp|cups?)\s+", raw, re.I)
    if m_concat and len(m_concat.group(1)) > 15:
        primary_for_match = m_concat.group(1)

    food_name, kcal_100g, p_100g, c_100g, f_100g, g_per_cup, g_per_unit = match_usda_food(primary_for_match)

    if kcal_100g == 0.0:
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": 0.0,
            "calories": 0,
            "protein_g": 0.0,
            "carbs_g": 0.0,
            "fat_g": 0.0,
            "note": "0 kcal",
        }

    if food_name == "Poultry / Meat Carcass (for stock)":
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": 200.0,
            "calories": 80,
            "protein_g": 10.0,
            "carbs_g": 0.0,
            "fat_g": 4.0,
            "note": "stock yield only",
        }

    def _finish(grams: float, note: str = "") -> dict[str, Any]:
        factor = grams / 100.0
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": round(grams, 1),
            "calories": round(kcal_100g * factor),
            "protein_g": round(p_100g * factor, 1),
            "carbs_g": round(c_100g * factor, 1),
            "fat_g": round(f_100g * factor, 1),
            "note": note,
        }

    segments, _rest = _extract_qty_unit_segments(raw)
    if not segments:
        if any(p in lower for p in ("to taste", "for garnish", "garnish", "as needed", "for serving", "for dusting")):
            return _finish(1.0, "trace (to taste / garnish)")
        if any(p in lower for p in ("for frying", "for deep-frying", "for pan-frying", "for greasing")):
            return _finish(20.0, "estimated oil absorbed")
        if food_name in ("Black / White Pepper", "Pakistani & Dry Spice Blends", "Fresh Herbs (Parsley / Cilantro / Basil / Mint / Dill)"):
            grams = 1.5
        else:
            grams = g_per_unit
        return _finish(grams, "estimated amount")

    size_mult = 1.0
    for _sz, mult, sz_re in _SIZE_RES:
        if sz_re.search(lower):
            size_mult = mult
            break

    total_grams = 0.0
    for qty, unit in segments:
        if unit in WEIGHT_UNITS_G:
            total_grams += qty * WEIGHT_UNITS_G[unit]
        elif unit in VOLUME_UNITS_CUP:
            total_grams += qty * VOLUME_UNITS_CUP[unit] * g_per_cup
        elif unit in ("clove", "cloves"):
            total_grams += qty * (3.0 if food_name == "Garlic" else g_per_unit)
        elif unit in ("sprig", "sprigs", "leaf", "leaves"):
            total_grams += qty * 1.5
        elif unit in ("slice", "slices", "rasher", "rashers"):
            if food_name == "Bacon / Pancetta":
                total_grams += qty * 28.0
            elif food_name.startswith("Bread"):
                total_grams += qty * 28.0
            elif food_name.startswith("Cheddar"):
                total_grams += qty * 21.0
            else:
                total_grams += qty * 20.0
        elif unit in ("stick", "sticks"):
            total_grams += qty * 113.4
        elif unit in ("can", "cans"):
            total_grams += qty * 400.0
        elif unit in ("bunch", "bunches"):
            total_grams += qty * 150.0
        elif unit in ("head", "heads"):
            total_grams += qty * (45.0 if food_name == "Garlic" else 500.0)
        elif unit in ("stalk", "stalks", "rib", "ribs"):
            total_grams += qty * (40.0 if food_name == "Celery" else g_per_unit)
        else:
            total_grams += qty * g_per_unit * size_mult

    note = ""
    if (
        kcal_100g >= 800
        and total_grams > 100
        and any(p in lower for p in ("for frying", "for deep-frying", "for deep frying", "for pan-frying", "for shallow-frying"))
    ):
        total_grams = total_grams * 0.12
        note = "~12% oil absorbed"

    return _finish(total_grams, note)


def calculate_recipe_calories(recipe: dict[str, Any]) -> dict[str, Any]:
    """Compute per-ingredient breakdown, total & per-serving calories and macros."""
    ingredients = recipe.get("ingredients") or []
    breakdown = [calculate_ingredient_calories(ing) for ing in ingredients]
    total_calories = sum(item["calories"] for item in breakdown)
    total_protein = round(sum(item["protein_g"] for item in breakdown), 1)
    total_carbs = round(sum(item["carbs_g"] for item in breakdown), 1)
    total_fat = round(sum(item["fat_g"] for item in breakdown), 1)
    servings = parse_servings(recipe.get("servings"))
    return {
        "nutrition_version": NUTRITION_VERSION,
        "total_calories": total_calories,
        "per_serving_calories": round(total_calories / servings) if servings > 0 else total_calories,
        "servings": servings,
        "total_protein_g": total_protein,
        "total_carbs_g": total_carbs,
        "total_fat_g": total_fat,
        "per_serving_protein_g": round(total_protein / servings, 1) if servings > 0 else total_protein,
        "per_serving_carbs_g": round(total_carbs / servings, 1) if servings > 0 else total_carbs,
        "per_serving_fat_g": round(total_fat / servings, 1) if servings > 0 else total_fat,
        "ingredient_calories": breakdown,
    }
