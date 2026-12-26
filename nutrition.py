"""
USDA FoodData Central-referenced ingredient calorie & weight calculator.

Parses natural-language recipe ingredient lines (mixed numbers, Unicode fractions,
ranges, compound "plus" expressions, parenthetical package weights like
"1 (10- to 12-ounce) bunch" or "(about 1 pound)", and size modifiers) and maps
them to USDA kcal/100g, ingredient-specific cup/tbsp/tsp densities, and
per-piece edible weights.
"""

from __future__ import annotations

import re
from typing import Any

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

# Equipment / non-food items that sometimes appear in dataset ingredient lists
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
# (canonical_name, kcal_per_100g, g_per_cup, g_per_unit, aliases)
USDA_FOOD_ENTRIES: list[tuple[str, float, float, float, list[str]]] = [
    # --- Zero / near-zero calorie seasonings, water, ice ---
    ("Water / Ice", 0.0, 237.0, 237.0, ["water", "ice water", "boiling water", "warm water", "cold water", "ice cubes", "ice"]),
    ("Salt", 0.0, 292.0, 1.0, ["kosher salt", "sea salt", "flaky sea salt", "table salt", "fine salt", "coarse salt", "salt"]),
    ("Black / White Pepper", 251.0, 116.0, 0.5, ["freshly ground black pepper", "ground black pepper", "freshly ground pepper", "ground pepper", "black pepper", "white pepper", "peppercorns", "peppercorn", "cracked pepper"]),
    ("Cooking Spray", 800.0, 216.0, 1.0, ["cooking spray", "nonstick spray", "vegetable oil spray"]),

    # --- Stock Carcass / Bones (used to make broth, not eaten whole) ---
    ("Poultry / Meat Carcass (for stock)", 4.0, 240.0, 200.0, ["turkey carcass", "chicken carcass", "rotisserie chicken carcasses", "carcass", "beef bones", "pork bones", "soup bones"]),

    # --- Oil-packed Seafood (must beat "olive oil") ---
    ("Tuna (Oil-Packed / Canned)", 198.0, 150.0, 142.0, ["tuna in olive oil", "tuna packed in olive oil", "tuna packed in oil", "canned tuna", "ahi tuna", "tuna steaks", "tuna"]),
    ("Sardines / Anchovies", 208.0, 150.0, 4.0, ["anchovies in olive oil", "sardines in olive oil", "anchovy fillets", "anchovies", "anchovy", "sardines", "mackerel"]),

    # --- Fats & Oils ---
    ("Olive Oil", 884.0, 216.0, 13.5, ["extra-virgin olive oil", "extra virgin olive oil", "olive oil"]),
    ("Vegetable / Canola / Neutral Oil", 884.0, 218.0, 13.6, ["vegetable oil", "canola oil", "grapeseed oil", "sunflower oil", "safflower oil", "corn oil", "peanut oil", "avocado oil", "neutral oil", "frying oil", "salad oil"]),
    ("Sesame Oil", 884.0, 218.0, 13.6, ["toasted sesame oil", "sesame oil", "dark sesame oil"]),
    ("Coconut Oil", 892.0, 218.0, 13.6, ["coconut oil", "virgin coconut oil"]),
    ("Chili Oil", 884.0, 218.0, 13.6, ["chili oil", "chile oil", "hot sesame oil"]),
    ("Butter", 717.0, 227.0, 113.4, ["unsalted butter", "salted butter", "clarified butter", "ghee", "brown butter", "butter"]),
    ("Margarine / Shortening", 717.0, 227.0, 113.4, ["margarine", "vegetable shortening", "shortening"]),
    ("Lard / Duck Fat / Bacon Fat", 900.0, 205.0, 12.8, ["lard", "duck fat", "bacon fat", "bacon drippings", "schmaltz", "pork fat"]),
    ("Mayonnaise", 680.0, 220.0, 13.8, ["mayonnaise", "mayo", "aioli"]),

    # --- Dairy & Eggs ---
    ("Whole Milk", 61.0, 244.0, 244.0, ["whole milk", "milk"]),
    ("Skim / Low-Fat Milk", 42.0, 245.0, 245.0, ["skim milk", "nonfat milk", "low-fat milk", "2% milk", "1% milk"]),
    ("Buttermilk", 40.0, 245.0, 245.0, ["buttermilk"]),
    ("Evaporated Milk", 134.0, 252.0, 340.0, ["evaporated milk"]),
    ("Sweetened Condensed Milk", 321.0, 306.0, 397.0, ["sweetened condensed milk", "condensed milk"]),
    ("Heavy Cream", 340.0, 238.0, 238.0, ["heavy whipping cream", "heavy cream", "whipping cream", "double cream"]),
    ("Half-and-Half", 130.0, 242.0, 242.0, ["half-and-half", "half and half", "light cream"]),
    ("Sour Cream / Crème Fraîche", 198.0, 230.0, 230.0, ["sour cream", "crème fraîche", "creme fraiche", "mexican crema", "crema"]),
    ("Greek Yogurt", 73.0, 245.0, 170.0, ["greek yogurt", "strained yogurt", "labneh"]),
    ("Plain Yogurt", 61.0, 245.0, 170.0, ["plain yogurt", "whole-milk yogurt", "low-fat yogurt", "yogurt"]),
    ("Cream Cheese", 342.0, 232.0, 227.0, ["cream cheese", "neufchatel", "mascarpone"]),
    ("Ricotta Cheese", 174.0, 246.0, 246.0, ["ricotta cheese", "whole-milk ricotta", "ricotta"]),
    ("Cottage Cheese", 98.0, 226.0, 226.0, ["cottage cheese"]),
    ("Parmesan / Pecorino", 431.0, 100.0, 100.0, ["parmigiano-reggiano", "parmesan cheese", "parmesan", "pecorino romano", "pecorino", "grana padano"]),
    ("Mozzarella", 280.0, 113.0, 227.0, ["fresh mozzarella", "shredded mozzarella", "mozzarella"]),
    ("Feta / Goat Cheese", 264.0, 150.0, 113.0, ["feta cheese", "feta", "goat cheese", "chèvre", "chevre", "queso fresco", "cotija"]),
    ("Cheddar / Monterey Jack / Gruyère / Swiss", 403.0, 113.0, 28.0, ["sharp cheddar", "cheddar cheese", "cheddar", "monterey jack", "pepper jack", "gruyère", "gruyere", "swiss cheese", "emmental", "fontina", "provolone", "gouda", "manchego", "halloumi", "paneer", "shredded cheese", "cheese"]),
    ("Blue Cheese / Gorgonzola", 353.0, 135.0, 113.0, ["blue cheese", "gorgonzola", "roquefort", "stilton"]),
    ("Brie / Camembert", 334.0, 144.0, 227.0, ["brie", "camembert"]),
    ("Large Egg", 143.0, 243.0, 50.0, ["large eggs", "large egg", "eggs", "egg", "beaten egg", "hard-boiled egg"]),
    ("Egg Yolk", 322.0, 243.0, 17.0, ["egg yolks", "egg yolk"]),
    ("Egg White", 52.0, 243.0, 33.0, ["egg whites", "egg white"]),

    # --- Plant Milks & Tofu ---
    ("Coconut Milk (Canned)", 230.0, 240.0, 400.0, ["unsweetened coconut milk", "coconut milk", "coconut cream"]),
    ("Almond / Oat / Soy Milk", 35.0, 240.0, 240.0, ["almond milk", "soy milk", "oat milk", "cashew milk"]),
    ("Tofu", 76.0, 252.0, 397.0, ["extra-firm tofu", "firm tofu", "silken tofu", "soft tofu", "tofu"]),
    ("Tempeh", 192.0, 166.0, 227.0, ["tempeh"]),

    # --- Poultry ---
    ("Chicken Breast", 120.0, 140.0, 174.0, ["boneless, skinless chicken breasts", "boneless skinless chicken breast", "chicken breast", "chicken breasts", "chicken cutlets", "chicken tenders"]),
    ("Chicken Thighs / Legs", 177.0, 140.0, 160.0, ["whole chicken legs", "chicken leg quarters", "chicken thighs", "chicken thigh", "chicken drumsticks", "chicken drumstick", "chicken legs", "chicken leg", "chicken wings", "chicken wing"]),
    ("Whole Chicken / Ground Chicken", 165.0, 140.0, 1360.0, ["whole chicken", "rotisserie chicken", "roasting chicken", "ground chicken", "chicken"]),
    ("Turkey", 147.0, 140.0, 170.0, ["ground turkey", "turkey breast", "turkey", "smoked turkey"]),
    ("Duck", 337.0, 140.0, 200.0, ["duck breast", "duck legs", "duck"]),

    # --- Meat & Pork ---
    ("Ground Beef", 254.0, 225.0, 113.0, ["ground beef", "lean ground beef", "beef chuck", "minced beef"]),
    ("Beef Steak / Roast", 215.0, 140.0, 225.0, ["sirloin", "ribeye", "rib-eye", "flank steak", "skirt steak", "strip steak", "tenderloin", "filet mignon", "beef stew meat", "brisket", "short ribs", "beef roast", "steak", "beef"]),
    ("Pork Tenderloin / Chops", 143.0, 140.0, 170.0, ["pork tenderloin", "pork loin", "pork chops", "pork chop", "pork shoulder", "pork butt", "ground pork", "pork belly", "pork"]),
    ("Bacon / Pancetta", 417.0, 140.0, 28.0, ["thick-cut bacon", "bacon", "pancetta", "guanciale", "prosciutto", "speck"]),
    ("Sausage / Chorizo", 301.0, 150.0, 85.0, ["italian sausage", "sweet italian sausage", "hot italian sausage", "andouille sausage", "chorizo", "kielbasa", "bratwurst", "sausage", "sausages"]),
    ("Ham", 145.0, 140.0, 28.0, ["deli ham", "smoked ham", "cooked ham", "country ham", "ham"]),
    ("Lamb", 258.0, 140.0, 170.0, ["ground lamb", "lamb chops", "lamb shoulder", "leg of lamb", "rack of lamb", "lamb"]),
    ("Veal", 172.0, 140.0, 170.0, ["veal cutlets", "ground veal", "veal"]),

    # --- Seafood ---
    ("Shrimp / Prawns", 85.0, 145.0, 15.0, ["medium uncooked shrimp", "large shrimp", "shrimp", "prawns", "langoustines"]),
    ("Salmon", 208.0, 150.0, 170.0, ["salmon fillet", "salmon fillets", "smoked salmon", "salmon"]),
    ("White Fish (Cod / Halibut / Tilapia / Sea Bass)", 96.0, 150.0, 170.0, ["cod", "halibut", "tilapia", "sea bass", "snapper", "trout", "haddock", "flounder", "sole", "mahi-mahi", "catfish", "monkfish", "swordfish", "fish fillets", "white fish"]),
    ("Scallops", 69.0, 150.0, 25.0, ["sea scallops", "bay scallops", "scallops"]),
    ("Crab / Lobster", 89.0, 135.0, 150.0, ["lump crabmeat", "crabmeat", "crab", "lobster tail", "lobster"]),
    ("Mussels / Clams / Oysters / Squid", 86.0, 150.0, 25.0, ["mussels", "clams", "oysters", "calamari", "squid", "octopus"]),

    # --- Grains, Pasta, Bread & Flour ---
    ("All-Purpose / Whole Wheat Flour", 364.0, 125.0, 125.0, ["all-purpose flour", "unbleached all-purpose flour", "bread flour", "cake flour", "whole wheat flour", "whole-wheat flour", "pastry flour", "self-rising flour", "semolina", "00 flour", "flour"]),
    ("Almond Flour", 579.0, 112.0, 112.0, ["almond flour", "almond meal"]),
    ("Cornmeal / Polenta / Masa", 370.0, 157.0, 157.0, ["cornmeal", "polenta", "grits", "masa harina", "corn flour"]),
    ("Cornstarch / Arrowroot / Tapioca", 381.0, 128.0, 8.0, ["cornstarch", "arrowroot", "tapioca starch", "potato starch"]),
    ("Pasta / Noodles (Dry)", 371.0, 105.0, 56.0, ["whole grain penne", "penne", "spaghetti", "linguine", "fettuccine", "rigatoni", "fusilli", "farfalle", "macaroni", "orzo", "lasagna noodles", "egg noodles", "rice noodles", "soba noodles", "udon noodles", "ramen noodles", "vermicelli", "angel hair", "tagliatelle", "pappardelle", "gnocchi", "pasta", "noodles"]),
    ("Rice (Dry White / Brown / Arborio / Sushi)", 365.0, 195.0, 195.0, ["short-grain white or sushi rice", "sushi rice", "arborio rice", "basmati rice", "jasmine rice", "long-grain white rice", "white rice", "brown rice", "wild rice", "risotto rice", "rice"]),
    ("Cooked Rice", 130.0, 158.0, 158.0, ["cooked rice", "cooked white rice", "cooked brown rice", "leftover rice"]),
    ("Quinoa (Dry)", 368.0, 170.0, 170.0, ["quinoa"]),
    ("Couscous / Bulgur / Farro / Barley", 356.0, 173.0, 173.0, ["couscous", "israeli couscous", "bulgur", "farro", "barley", "pearl barley", "millet", "freekeh", "wheat berries"]),
    ("Rolled Oats / Oatmeal", 389.0, 81.0, 81.0, ["rolled oats", "old-fashioned oats", "quick oats", "steel-cut oats", "oats"]),
    ("Breadcrumbs / Panko", 395.0, 108.0, 108.0, ["panko breadcrumbs", "panko", "breadcrumbs", "bread crumbs"]),
    ("Bread / Baguette / Brioche / Ciabatta", 265.0, 60.0, 28.0, ["sourdough bread", "french bread", "baguette", "ciabatta", "brioche", "challah", "white bread", "whole wheat bread", "country bread", "sandwich bread", "toast", "bread", "rolls", "buns", "english muffin", "croissant"]),
    ("Pita / Naan / Flatbread", 275.0, 60.0, 60.0, ["pita bread", "pita", "naan", "flatbread", "lavash"]),
    ("Tortillas", 237.0, 60.0, 45.0, ["corn tortillas", "flour tortillas", "tortillas", "tortilla"]),
    ("Rice Paper / Wonton / Dumpling Wrappers", 295.0, 100.0, 9.0, ["rice-paper rounds", "rice paper", "wonton wrappers", "dumpling wrappers", "egg roll wrappers", "spring roll wrappers", "gyoza wrappers"]),
    ("Pie Crust / Puff Pastry / Phyllo", 450.0, 120.0, 227.0, ["puff pastry", "pastry dough", "pie crust", "pie dough", "phyllo dough", "filo", "pizza dough"]),

    # --- Beans, Lentils & Legumes ---
    ("Chickpeas / Garbanzo (Cooked / Canned)", 164.0, 164.0, 425.0, ["chickpeas", "garbanzo beans"]),
    ("Black / Kidney / Pinto / Cannellini Beans (Cooked/Canned)", 127.0, 177.0, 425.0, ["black beans", "kidney beans", "pinto beans", "cannellini beans", "white beans", "navy beans", "great northern beans", "butter beans", "fava beans", "refried beans", "black bean spread", "beans"]),
    ("Lentils (Dry)", 352.0, 192.0, 192.0, ["red lentils", "green lentils", "brown lentils", "french lentils", "lentils"]),
    ("Dried Beans / Split Peas", 341.0, 195.0, 195.0, ["dried beans", "split peas", "black-eyed peas"]),
    ("Edamame", 121.0, 155.0, 155.0, ["edamame"]),
    ("Hummus", 166.0, 246.0, 246.0, ["hummus"]),

    # --- Vegetables ---
    ("Onion / Red Onion / Yellow Onion", 40.0, 160.0, 110.0, ["red onion", "yellow onion", "white onion", "sweet onion", "vidalia onion", "pearl onions", "onions", "onion"]),
    ("Shallot", 72.0, 160.0, 30.0, ["shallots", "shallot"]),
    ("Scallions / Green Onions", 32.0, 100.0, 15.0, ["scallions", "scallion", "green onions", "green onion", "spring onions"]),
    ("Leek", 61.0, 89.0, 89.0, ["leeks", "leek"]),
    ("Garlic", 149.0, 136.0, 3.0, ["garlic cloves", "garlic clove", "garlic"]),
    ("Ginger", 80.0, 96.0, 24.0, ["fresh ginger", "gingerroot", "ginger"]),
    ("Tomatoes / Cherry Tomatoes", 18.0, 160.0, 123.0, ["cherry tomatoes", "grape tomatoes", "plum tomatoes", "roma tomatoes", "heirloom tomatoes", "beefsteak tomatoes", "vine-ripened tomatoes", "tomatoes", "tomato"]),
    ("Canned Diced / Crushed / Whole Tomatoes", 32.0, 245.0, 411.0, ["diced tomatoes", "crushed tomatoes", "whole peeled tomatoes", "stewed tomatoes", "fire-roasted tomatoes", "san marzano tomatoes", "passata", "tomato puree"]),
    ("Tomato Paste", 82.0, 262.0, 16.0, ["tomato paste"]),
    ("Tomato / Marinara Sauce", 55.0, 245.0, 425.0, ["marinara sauce", "tomato sauce", "pasta sauce"]),
    ("Sun-Dried Tomatoes", 258.0, 54.0, 2.0, ["sun-dried tomatoes", "sundried tomatoes"]),
    ("Bell Pepper", 26.0, 149.0, 119.0, ["red bell pepper", "green bell pepper", "yellow bell pepper", "orange bell pepper", "bell peppers", "bell pepper", "sweet pepper"]),
    ("Chili Peppers / Jalapeño / Serrano / Poblano", 40.0, 150.0, 18.0, ["jalapeño", "jalapeno", "serrano", "habanero", "poblano", "anaheim", "fresno", "thai chili", "chile pepper", "chili pepper", "green chiles"]),
    ("Carrot", 41.0, 128.0, 61.0, ["carrots", "carrot", "baby carrots"]),
    ("Celery", 16.0, 101.0, 40.0, ["celery stalks", "celery stalk", "celery ribs", "celery"]),
    ("Potato", 77.0, 150.0, 173.0, ["russet potatoes", "yukon gold potatoes", "red potatoes", "fingerling potatoes", "baby potatoes", "new potatoes", "potatoes", "potato"]),
    ("Sweet Potato / Yam", 86.0, 133.0, 130.0, ["sweet potatoes", "sweet potato", "yams", "yam"]),
    ("Spinach", 23.0, 30.0, 283.0, ["baby spinach", "flat-leaf spinach", "spinach"]),
    ("Kale / Collard Greens / Swiss Chard / Arugula", 35.0, 67.0, 227.0, ["kale", "lacinato kale", "collard greens", "swiss chard", "chard", "arugula", "watercress", "mustard greens", "bok choy", "escarole", "radicchio"]),
    ("Lettuce / Romaine / Mixed Greens", 15.0, 47.0, 200.0, ["romaine", "iceberg lettuce", "butter lettuce", "bibb lettuce", "mixed greens", "spring mix", "lettuce"]),
    ("Cabbage / Napa Cabbage", 25.0, 89.0, 900.0, ["red cabbage", "green cabbage", "napa cabbage", "savoy cabbage", "cabbage"]),
    ("Kimchi", 15.0, 150.0, 150.0, ["kimchi"]),
    ("Broccoli / Broccolini", 34.0, 91.0, 150.0, ["broccoli florets", "broccoli", "broccolini", "rapini", "broccoli rabe"]),
    ("Cauliflower", 25.0, 107.0, 575.0, ["cauliflower"]),
    ("Brussels Sprouts", 43.0, 88.0, 19.0, ["brussels sprouts", "brussel sprouts"]),
    ("Asparagus", 20.0, 134.0, 16.0, ["asparagus"]),
    ("Green Beans / Haricots Verts", 31.0, 100.0, 5.5, ["green beans", "string beans", "haricots verts", "snap peas", "snow peas"]),
    ("Green Peas", 81.0, 145.0, 145.0, ["green peas", "frozen peas", "sweet peas", "english peas", "peas"]),
    ("Zucchini / Yellow Squash", 17.0, 124.0, 196.0, ["zucchini", "yellow squash", "summer squash", "courgette"]),
    ("Butternut / Acorn / Winter Squash / Pumpkin", 45.0, 140.0, 900.0, ["butternut squash", "acorn squash", "spaghetti squash", "kabocha", "delicata", "pumpkin puree", "pumpkin"]),
    ("Eggplant", 25.0, 82.0, 458.0, ["eggplant", "japanese eggplant", "aubergine"]),
    ("Mushrooms", 22.0, 70.0, 18.0, ["cremini mushrooms", "button mushrooms", "portobello", "shiitake", "oyster mushrooms", "chanterelles", "porcini", "mushrooms", "mushroom"]),
    ("Corn Kernels", 86.0, 154.0, 90.0, ["sweet corn", "corn kernels", "frozen corn", "canned corn", "corn on the cob", "ears of corn", "corn"]),
    ("Cucumber", 15.0, 104.0, 301.0, ["english cucumber", "persian cucumber", "cucumbers", "cucumber"]),
    ("Avocado", 160.0, 150.0, 150.0, ["avocados", "avocado"]),
    ("Beet / Radish / Turnip / Parsnip", 43.0, 136.0, 82.0, ["beets", "beet", "radishes", "radish", "daikon", "turnips", "turnip", "parsnips", "parsnip", "rutabaga", "celeriac"]),
    ("Fennel", 31.0, 87.0, 234.0, ["fennel bulb", "fennel"]),
    ("Artichoke Hearts", 47.0, 168.0, 40.0, ["artichoke hearts", "artichokes", "artichoke"]),
    ("Olives", 115.0, 135.0, 4.0, ["kalamata olives", "black olives", "green olives", "castelvetrano olives", "olives"]),
    ("Capers", 23.0, 138.0, 8.6, ["capers"]),
    ("Bean Sprouts / Alfalfa Sprouts", 30.0, 104.0, 104.0, ["soybean or mung-bean sprouts", "mung-bean sprouts", "bean sprouts", "sprouts"]),
    ("Fiddlehead Ferns", 34.0, 110.0, 110.0, ["fiddlehead fern", "fiddlehead"]),
    ("Okra", 33.0, 100.0, 12.0, ["okra"]),

    # --- Fresh Herbs ---
    ("Fresh Herbs (Parsley / Cilantro / Basil / Mint / Dill)", 36.0, 40.0, 1.0, ["flat-leaf parsley", "italian parsley", "parsley", "cilantro", "coriander leaves", "fresh basil", "basil", "fresh mint", "mint", "fresh dill", "dill", "chives", "tarragon", "chervil", "oregano", "thyme", "rosemary", "sage", "marjoram", "bay leaf", "bay leaves", "lemongrass"]),

    # --- Fruits ---
    ("Lemon / Lime (Juice & Whole)", 29.0, 244.0, 45.0, ["lemon juice", "fresh lemon juice", "lime juice", "fresh lime juice", "lemon zest", "lime zest", "lemons", "lemon", "limes", "lime"]),
    ("Orange / Grapefruit / Tangerine", 47.0, 248.0, 131.0, ["orange juice", "orange zest", "blood orange", "oranges", "orange", "grapefruit", "tangerine", "clementine", "mandarin"]),
    ("Apple", 52.0, 125.0, 182.0, ["granny smith", "honeycrisp", "apples", "apple"]),
    ("Pear", 57.0, 140.0, 178.0, ["pears", "pear"]),
    ("Banana", 89.0, 150.0, 118.0, ["bananas", "banana", "plantain"]),
    ("Berries (Strawberries / Blueberries / Raspberries / Blackberries)", 43.0, 148.0, 12.0, ["strawberries", "blueberries", "raspberries", "blackberries", "cranberries", "berries"]),
    ("Mango / Pineapple / Papaya / Peach / Plum", 55.0, 165.0, 150.0, ["mango", "pineapple", "papaya", "peaches", "peach", "nectarine", "plums", "plum", "apricots", "apricot", "cherries", "cherry", "figs", "fig", "pomegranate"]),
    ("Raisins / Dried Cranberries / Dates", 299.0, 145.0, 24.0, ["raisins", "golden raisins", "currants", "dried cranberries", "dried cherries", "dried apricots", "dates", "medjool dates", "prunes", "dried figs"]),
    ("Shredded Coconut", 660.0, 85.0, 85.0, ["shredded coconut", "flaked coconut", "desiccated coconut"]),

    # --- Nuts & Seeds ---
    ("Almonds", 579.0, 143.0, 1.2, ["sliced almonds", "slivered almonds", "almonds", "almond"]),
    ("Walnuts", 654.0, 117.0, 4.0, ["walnuts", "walnut"]),
    ("Pecans", 691.0, 109.0, 4.0, ["pecans", "pecan"]),
    ("Pine Nuts", 673.0, 135.0, 135.0, ["pine nuts", "pignoli"]),
    ("Cashews", 553.0, 137.0, 1.5, ["cashews", "cashew"]),
    ("Peanuts", 567.0, 146.0, 1.0, ["peanuts", "roasted peanuts"]),
    ("Pistachios / Hazelnuts / Macadamia", 600.0, 130.0, 1.5, ["pistachios", "hazelnuts", "filberts", "macadamia", "pecan halves", "mixed nuts"]),
    ("Peanut Butter / Almond Butter / Tahini", 595.0, 258.0, 16.0, ["peanut butter", "almond butter", "cashew butter", "tahini", "sesame paste"]),
    ("Sesame Seeds / Pumpkin Seeds / Sunflower Seeds / Chia / Flax", 560.0, 140.0, 9.0, ["sesame seeds", "toasted sesame seeds", "pepitas", "pumpkin seeds", "sunflower seeds", "chia seeds", "flaxseed", "flax seeds", "poppy seeds"]),

    # --- Sweeteners & Baking ---
    ("Granulated / Cane Sugar", 387.0, 200.0, 12.5, ["granulated sugar", "white sugar", "cane sugar", "superfine sugar", "sugar"]),
    ("Brown Sugar", 380.0, 220.0, 13.8, ["dark brown sugar", "light brown sugar", "brown sugar", "muscovado"]),
    ("Powdered / Confectioners' Sugar", 389.0, 120.0, 7.5, ["powdered sugar", "confectioners' sugar", "confectioners sugar", "icing sugar"]),
    ("Honey / Maple Syrup / Agave / Molasses", 304.0, 330.0, 21.0, ["honey", "maple syrup", "pure maple syrup", "agave", "corn syrup", "molasses", "golden syrup"]),
    ("Chocolate / Chocolate Chips", 546.0, 170.0, 28.0, ["bittersweet chocolate", "semisweet chocolate", "dark chocolate", "milk chocolate", "white chocolate", "chocolate chips", "chocolate"]),
    ("Cocoa Powder", 228.0, 86.0, 5.4, ["unsweetened cocoa powder", "dutch-process cocoa", "cocoa powder"]),
    ("Jam / Marmalade / Preserves", 278.0, 320.0, 20.0, ["jam", "jelly", "marmalade", "preserves", "apricot jam", "strawberry jam"]),
    ("Vanilla / Almond Extract", 288.0, 208.0, 4.2, ["vanilla extract", "pure vanilla extract", "almond extract", "vanilla bean paste", "vanilla bean", "vanilla"]),
    ("Gelatin", 335.0, 150.0, 7.0, ["unflavored gelatin", "gelatin"]),
    ("Baking Powder / Baking Soda / Yeast", 53.0, 220.0, 4.6, ["baking powder", "baking soda", "active dry yeast", "instant yeast", "yeast"]),

    # --- Broths, Stocks, Condiments & Sauces ---
    ("Chicken / Beef / Vegetable Broth / Stock", 15.0, 240.0, 240.0, ["chicken broth", "chicken stock", "beef broth", "beef stock", "vegetable broth", "vegetable stock", "clam juice", "dashi", "fish stock", "broth", "stock"]),
    ("Soy Sauce / Tamari / Fish Sauce", 53.0, 255.0, 16.0, ["soy sauce", "low-sodium soy sauce", "tamari", "fish sauce", "worcestershire sauce", "worcestershire", "maggi"]),
    ("Oyster / Hoisin / Teriyaki Sauce", 150.0, 270.0, 18.0, ["oyster sauce", "hoisin sauce", "teriyaki sauce", "barbecue sauce", "bbq sauce"]),
    ("Vinegar (Balsamic / Red Wine / Rice / Apple Cider)", 21.0, 240.0, 15.0, ["balsamic vinegar", "red wine vinegar", "white wine vinegar", "apple cider vinegar", "cider vinegar", "rice vinegar", "sherry vinegar", "champagne vinegar", "distilled white vinegar", "vinegar"]),
    ("Mustard (Dijon / Whole-Grain / Yellow)", 66.0, 250.0, 15.0, ["dijon mustard", "whole-grain mustard", "yellow mustard", "spicy brown mustard", "mustard"]),
    ("Hot Sauce / Sriracha / Harissa / Gochujang", 90.0, 250.0, 15.0, ["hot sauce", "sriracha", "tabasco", "sambal oelek", "gochujang", "harissa", "chili paste", "curry paste", "miso", "white miso", "red miso", "ketchup"]),
    ("Pesto", 450.0, 240.0, 15.0, ["basil pesto", "pesto"]),

    # --- Wine, Beer & Spirits (cooking) ---
    ("Wine / Sherry / Sake / Mirin", 85.0, 236.0, 15.0, ["dry white wine", "white wine", "red wine", "dry red wine", "marsala", "sherry", "dry sherry", "shaoxing wine", "sake", "mirin", "vermouth"]),
    ("Beer / Cider", 43.0, 236.0, 355.0, ["beer", "lager", "stout", "ale", "hard cider", "apple cider"]),
    ("Spirits (Rum / Bourbon / Brandy / Vodka / Tequila)", 231.0, 222.0, 14.0, ["bourbon", "whiskey", "rum", "dark rum", "brandy", "cognac", "vodka", "tequila", "gin", "grand marnier", "amaretto"]),

    # --- Dry Spices & Seasonings ---
    ("Dry Spices & Seasonings", 280.0, 110.0, 2.5, [
        "paprika", "smoked paprika", "cumin", "ground cumin", "cumin seeds",
        "coriander", "ground coriander", "turmeric", "cinnamon", "nutmeg",
        "whole clove", "whole cloves", "cloves", "allspice", "cardamom", "ginger powder", "ground ginger",
        "garlic powder", "onion powder", "chili powder", "cayenne", "red-pepper flakes", "red pepper flakes",
        "crushed red pepper", "italian seasoning", "herbes de provence", "garam masala",
        "curry powder", "five-spice", "chinese five-spice", "za'atar", "sumac",
        "dried oregano", "dried thyme", "dried basil", "dried rosemary", "dried sage",
        "fennel seeds", "mustard seeds", "celery salt", "caraway seeds", "saffron",
        "star anise", "anise", "taco seasoning", "old bay",
    ]),
]

# Precompile alias regexes once at module load for fast (<0.5s for 16k lines) lookup
_ALIAS_LOOKUP: list[tuple[re.Pattern[str], str, float, float, float]] = []
_tmp_aliases: list[tuple[str, str, float, float, float]] = []
for _name, _kcal, _g_cup, _g_unit, _aliases in USDA_FOOD_ENTRIES:
    for _alias in _aliases:
        _tmp_aliases.append((_alias.lower(), _name, _kcal, _g_cup, _g_unit))
_tmp_aliases.sort(key=lambda x: len(x[0]), reverse=True)
for _alias, _name, _kcal, _g_cup, _g_unit in _tmp_aliases:
    _pat = re.compile(r"(?<![a-z])" + re.escape(_alias) + r"(?![a-z])")
    _ALIAS_LOOKUP.append((_pat, _name, _kcal, _g_cup, _g_unit))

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


def match_usda_food(ingredient_text: str) -> tuple[str, float, float, float]:
    """Match an ingredient string to (canonical_name, kcal_per_100g, g_per_cup, g_per_unit)."""
    lower = ingredient_text.lower()
    # Check primary clause before any "plus" or concatenated second ingredient
    for pat, name, kcal, g_cup, g_unit in _ALIAS_LOOKUP:
        if pat.search(lower):
            return name, kcal, g_cup, g_unit
    return "Other Ingredient (estimated)", 110.0, 150.0, 50.0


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
                # Package multiplier only for container units (e.g. "2 (14.5-oz) cans", "1 (10-oz) bunch")
                is_container = u1 in ("can", "cans", "jar", "jars", "package", "packages", "pkg", "bag", "bags", "box", "boxes", "bottle", "bottles", "bunch", "bunches", "envelope", "envelopes", "packet", "packets")
                if is_container and "about" not in lower and "approx" not in lower:
                    segments.append((q1 * pq, pu))
                else:
                    # Total weight/volume given in parens (e.g. "18 jumbo shrimp (1 1/2 to 2 pounds)", "1 large onion (about 1 pound)")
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
    """Calculate accurate weight (grams) and calories (kcal) for a single ingredient line."""
    raw = (ingredient_text or "").strip()
    if not raw:
        return {
            "ingredient": raw,
            "matched_food": "Empty",
            "grams": 0.0,
            "calories": 0,
            "note": "",
        }

    lower = raw.lower()
    if EQUIPMENT_PATTERNS.search(lower):
        return {
            "ingredient": raw,
            "matched_food": "Equipment / Non-food",
            "grams": 0.0,
            "calories": 0,
            "note": "equipment (0 kcal)",
        }

    # If a dataset line has a second concatenated ingredient (e.g. "1 2-pound head of cauliflower... 4 tablespoons vegetable oil"),
    # use the leading clause before the embedded oil/seasoning for primary matching.
    primary_for_match = raw
    m_concat = re.match(r"^(.+?)\s+\d+(?:\s+\d+/\d+)?\s+(?:tablespoons?|tbsp|teaspoons?|tsp|cups?)\s+", raw, re.I)
    if m_concat and len(m_concat.group(1)) > 15:
        primary_for_match = m_concat.group(1)

    food_name, kcal_100g, g_per_cup, g_per_unit = match_usda_food(primary_for_match)

    if kcal_100g == 0.0:
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": 0.0,
            "calories": 0,
            "note": "0 kcal",
        }

    if food_name == "Poultry / Meat Carcass (for stock)":
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": 200.0,
            "calories": 80,
            "note": "stock yield only",
        }

    segments, _rest = _extract_qty_unit_segments(raw)
    if not segments:
        if any(p in lower for p in ("to taste", "for garnish", "garnish", "as needed", "for serving", "for dusting")):
            return {
                "ingredient": raw,
                "matched_food": food_name,
                "grams": 1.0,
                "calories": round(kcal_100g * 0.01),
                "note": "trace (to taste / garnish)",
            }
        if any(p in lower for p in ("for frying", "for deep-frying", "for pan-frying", "for greasing")):
            grams = 20.0
            return {
                "ingredient": raw,
                "matched_food": food_name,
                "grams": grams,
                "calories": round(grams * kcal_100g / 100.0),
                "note": "estimated oil absorbed",
            }
        if food_name in ("Black / White Pepper", "Dry Spices & Seasonings", "Fresh Herbs (Parsley / Cilantro / Basil / Mint / Dill)"):
            grams = 1.5
        else:
            grams = g_per_unit
        return {
            "ingredient": raw,
            "matched_food": food_name,
            "grams": round(grams, 1),
            "calories": round(grams * kcal_100g / 100.0),
            "note": "estimated amount",
        }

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

    # Frying oil bath: only ~12% is absorbed into the food when > 100g oil is specified for frying
    note = ""
    if (
        kcal_100g >= 800
        and total_grams > 100
        and any(p in lower for p in ("for frying", "for deep-frying", "for deep frying", "for pan-frying", "for shallow-frying"))
    ):
        total_grams = total_grams * 0.12
        note = "~12% oil absorbed"

    kcal = round(total_grams * kcal_100g / 100.0)
    return {
        "ingredient": raw,
        "matched_food": food_name,
        "grams": round(total_grams, 1),
        "calories": kcal,
        "note": note,
    }


def calculate_recipe_calories(recipe: dict[str, Any]) -> dict[str, Any]:
    """Compute per-ingredient breakdown, total dish calories, and per-serving calories."""
    ingredients = recipe.get("ingredients") or []
    breakdown = [calculate_ingredient_calories(ing) for ing in ingredients]
    total_calories = sum(item["calories"] for item in breakdown)
    servings = parse_servings(recipe.get("servings"))
    per_serving = round(total_calories / servings) if servings > 0 else total_calories
    return {
        "total_calories": total_calories,
        "per_serving_calories": per_serving,
        "servings": servings,
        "ingredient_calories": breakdown,
    }
