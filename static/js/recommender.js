/**
 * SousChef Item-Based Collaborative Filtering Recommender
 * Plain, readable module with localStorage persistence (ready to swap to a backend later).
 */
(function (global) {
  const INTERACTIONS_KEY = "souschef_interactions_v1";
  const USER_ID_KEY = "souschef_user_id_v1";
  const ONBOARDING_CUISINES_KEY = "souschef_onboarding_cuisines_v1";

  const SIGNAL_WEIGHTS = {
    view: 1,
    save: 3,
    cooked: 4,
    like: 5,
    not_interested: -3,
  };

  let _recipes = [];
  let _recipeById = new Map();
  let _demoInteractions = [];
  let _itemSimCache = null;

  // ---------------- Storage Helpers ----------------
  function getUserId() {
    let id = localStorage.getItem(USER_ID_KEY);
    if (!id) {
      id = "user_" + Math.random().toString(36).slice(2, 10);
      localStorage.setItem(USER_ID_KEY, id);
    }
    return id;
  }

  function loadStoredInteractions() {
    try {
      const raw = JSON.parse(localStorage.getItem(INTERACTIONS_KEY) || "[]");
      return Array.isArray(raw) ? raw : [];
    } catch {
      return [];
    }
  }

  function saveStoredInteractions(list) {
    localStorage.setItem(INTERACTIONS_KEY, JSON.stringify(list));
    _itemSimCache = null; // invalidate cached similarity matrix
  }

  function getOnboardingCuisines() {
    try {
      const raw = JSON.parse(localStorage.getItem(ONBOARDING_CUISINES_KEY) || "[]");
      return Array.isArray(raw) ? raw : [];
    } catch {
      return [];
    }
  }

  function saveOnboardingCuisines(cuisines) {
    localStorage.setItem(ONBOARDING_CUISINES_KEY, JSON.stringify(cuisines || []));
  }

  // ---------------- Demo Data (Clearly Marked) ----------------
  // Seeded simulated demo users so item-based CF & "Most Popular" work out of the box.
  function buildDemoInteractions(recipes) {
    if (!recipes.length) return [];

    const pickByCuisine = (cuisine, count) =>
      recipes.filter((r) => (r.cuisines || []).includes(cuisine)).slice(0, count);

    const quickOnes = recipes.filter((r) => r.cooking_time <= 25).slice(0, 8);
    const italian = pickByCuisine("Italian", 7);
    const mexican = pickByCuisine("Mexican", 6);
    const indian = pickByCuisine("Indian", 6);
    const asian = [
      ...pickByCuisine("Japanese", 3),
      ...pickByCuisine("Korean", 3),
      ...pickByCuisine("Thai", 3),
    ];
    const french = pickByCuisine("French", 5);

    const demoProfiles = [
      { userId: "demo_pasta_lover", items: [...italian.slice(0, 5), ...french.slice(0, 2)], type: "like" },
      { userId: "demo_weeknight_cook", items: [...quickOnes.slice(0, 5), ...italian.slice(0, 2)], type: "cooked" },
      { userId: "demo_spice_fan", items: [...indian.slice(0, 5), ...mexican.slice(0, 2)], type: "like" },
      { userId: "demo_asian_kitchen", items: [...asian.slice(0, 6), ...quickOnes.slice(0, 2)], type: "save" },
      { userId: "demo_taco_night", items: [...mexican.slice(0, 5), ...quickOnes.slice(2, 5)], type: "cooked" },
      { userId: "demo_bistro_chef", items: [...french.slice(0, 4), ...italian.slice(1, 4)], type: "save" },
    ];

    const seeded = [];
    const baseTs = Date.now() - 86400000 * 7;
    demoProfiles.forEach((profile, pIdx) => {
      profile.items.forEach((r, iIdx) => {
        if (!r) return;
        seeded.push({
          userId: profile.userId,
          recipeId: r.id,
          type: profile.type,
          weight: SIGNAL_WEIGHTS[profile.type] || 3,
          timestamp: baseTs + pIdx * 10000 + iIdx * 1000,
          isDemo: true,
        });
      });
    });
    return seeded;
  }

  // ---------------- Init & Recording ----------------
  function init(recipes) {
    _recipes = Array.isArray(recipes) ? recipes : [];
    _recipeById = new Map(_recipes.map((r) => [r.id, r]));
    _demoInteractions = buildDemoInteractions(_recipes);
    _itemSimCache = null;
  }

  function recordInteraction(userId, recipeId, type) {
    if (recipeId === undefined || recipeId === null || recipeId < 0) return;
    const weight = SIGNAL_WEIGHTS[type];
    if (weight === undefined) return;

    const uid = userId || getUserId();
    const list = loadStoredInteractions();

    // Avoid duplicate rapid "view" spam for the same recipe
    if (type === "view") {
      const recent = list.find(
        (i) => i.userId === uid && i.recipeId === recipeId && i.type === "view" && Date.now() - i.timestamp < 60000
      );
      if (recent) return;
    }

    // If user marks "not_interested", remove previous signals for this recipe.
    // If user marks "like", remove previous "like" or "not_interested" so it toggles cleanly.
    let updated = list;
    if (type === "not_interested") {
      updated = list.filter((i) => !(i.userId === uid && i.recipeId === recipeId));
    } else if (type === "like") {
      updated = list.filter(
        (i) => !(i.userId === uid && i.recipeId === recipeId && (i.type === "like" || i.type === "not_interested"))
      );
    }

    updated.push({
      userId: uid,
      recipeId,
      type,
      weight,
      timestamp: Date.now(),
    });
    saveStoredInteractions(updated);
  }

  function getRecipeReaction(userId, recipeId) {
    if (recipeId === undefined || recipeId === null || recipeId < 0) return null;
    const uid = userId || getUserId();
    const list = loadStoredInteractions().filter(
      (i) => i.userId === uid && i.recipeId === recipeId && (i.type === "like" || i.type === "not_interested")
    );
    if (!list.length) return null;
    return list[list.length - 1].type;
  }

  function toggleReaction(userId, recipeId, type) {
    if (recipeId === undefined || recipeId === null || recipeId < 0) return null;
    if (type !== "like" && type !== "not_interested") return null;
    const uid = userId || getUserId();
    const current = getRecipeReaction(uid, recipeId);
    if (current === type) {
      const remaining = loadStoredInteractions().filter(
        (i) => !(i.userId === uid && i.recipeId === recipeId && i.type === type)
      );
      saveStoredInteractions(remaining);
      return null;
    }
    recordInteraction(uid, recipeId, type);
    return type;
  }

  function getUserInteractions(userId) {
    const uid = userId || getUserId();
    return loadStoredInteractions().filter((i) => i.userId === uid);
  }

  function resetRecommendations(userId) {
    const uid = userId || getUserId();
    const remaining = loadStoredInteractions().filter((i) => i.userId !== uid);
    saveStoredInteractions(remaining);
    localStorage.removeItem(ONBOARDING_CUISINES_KEY);
  }

  // ---------------- Matrix & Cosine Similarity ----------------
  function getAllInteractions() {
    return [..._demoInteractions, ...loadStoredInteractions()];
  }

  function buildUserRecipeMatrix() {
    // Map: recipeId -> Map(userId -> totalWeight)
    const itemVectors = new Map();
    const itemNorms = new Map();

    for (const inter of getAllInteractions()) {
      if (!_recipeById.has(inter.recipeId)) continue;
      if (!itemVectors.has(inter.recipeId)) {
        itemVectors.set(inter.recipeId, new Map());
      }
      const vec = itemVectors.get(inter.recipeId);
      vec.set(inter.userId, (vec.get(inter.userId) || 0) + inter.weight);
    }

    for (const [rid, vec] of itemVectors.entries()) {
      let sumSq = 0;
      for (const w of vec.values()) {
        if (w > 0) sumSq += w * w;
      }
      itemNorms.set(rid, Math.sqrt(sumSq));
    }

    return { itemVectors, itemNorms };
  }

  function collaborativeCosine(ridA, ridB, matrix) {
    if (ridA === ridB) return 1;
    const vecA = matrix.itemVectors.get(ridA);
    const vecB = matrix.itemVectors.get(ridB);
    const normA = matrix.itemNorms.get(ridA) || 0;
    const normB = matrix.itemNorms.get(ridB) || 0;
    if (!vecA || !vecB || normA === 0 || normB === 0) return 0;

    let dot = 0;
    for (const [uid, wA] of vecA.entries()) {
      if (wA <= 0) continue;
      const wB = vecB.get(uid);
      if (wB && wB > 0) dot += wA * wB;
    }
    return dot / (normA * normB);
  }

  // Content-based similarity fallback (shared cuisine, dish_types, ingredient_tags, techniques)
  function contentSimilarity(recipeA, recipeB) {
    if (!recipeA || !recipeB || recipeA.id === recipeB.id) return 0;
    const tagsA = new Set([
      ...(recipeA.cuisines || []).map((c) => "c:" + c),
      ...(recipeA.cuisines || []).map((c) => "c2:" + c),
      ...(recipeA.dish_types || []).map((d) => "d:" + d),
      ...(recipeA.ingredient_tags || []).map((t) => "i:" + t),
      ...(recipeA.techniques || []).map((t) => "t:" + t),
    ]);
    const tagsB = new Set([
      ...(recipeB.cuisines || []).map((c) => "c:" + c),
      ...(recipeB.cuisines || []).map((c) => "c2:" + c),
      ...(recipeB.dish_types || []).map((d) => "d:" + d),
      ...(recipeB.ingredient_tags || []).map((t) => "i:" + t),
      ...(recipeB.techniques || []).map((t) => "t:" + t),
    ]);
    if (!tagsA.size || !tagsB.size) return 0;
    let overlap = 0;
    for (const tag of tagsA) {
      if (tagsB.has(tag)) overlap += 1;
    }
    return overlap / Math.sqrt(tagsA.size * tagsB.size);
  }

  function getUserRecipeScores(userId) {
    const scores = new Map();
    const actions = new Map();
    for (const inter of getUserInteractions(userId)) {
      scores.set(inter.recipeId, (scores.get(inter.recipeId) || 0) + inter.weight);
      if (!actions.has(inter.recipeId) || inter.weight > actions.get(inter.recipeId).weight) {
        actions.set(inter.recipeId, inter);
      }
    }
    return { scores, actions };
  }

  function formatActionReason(inter, recipeTitle) {
    if (!inter) return `Similar to ${recipeTitle}`;
    if (inter.type === "cooked") return `Because you cooked ${recipeTitle}`;
    if (inter.type === "save") return `Because you saved ${recipeTitle}`;
    if (inter.type === "like") return `Because you liked ${recipeTitle}`;
    return `Because you viewed ${recipeTitle}`;
  }

  // ---------------- Public Recommender API ----------------
  function getSimilarRecipes(recipeId, n = 10, filterFn = null) {
    const target = _recipeById.get(recipeId);
    if (!target) return [];
    const matrix = buildUserRecipeMatrix();

    const scored = [];
    for (const cand of _recipes) {
      if (cand.id === recipeId) continue;
      if (filterFn && !filterFn(cand)) continue;
      const cf = collaborativeCosine(recipeId, cand.id, matrix);
      const cb = contentSimilarity(target, cand);
      const total = cf * 0.65 + cb * 0.35;
      if (total > 0) {
        const reason =
          cf > 0.15
            ? `Popular with people who made ${target.title}`
            : `Similar to ${target.title}`;
        scored.push({
          ...cand,
          recommend_reason: reason,
          _score: total,
        });
      }
    }

    scored.sort((a, b) => b._score - a._score);
    return scored.slice(0, n);
  }

  function getMostPopular(n = 12, filterFn = null) {
    const popCounts = new Map();
    for (const inter of getAllInteractions()) {
      if (inter.weight <= 0) continue;
      popCounts.set(inter.recipeId, (popCounts.get(inter.recipeId) || 0) + inter.weight);
    }

    const candidates = _recipes.filter((r) => !filterFn || filterFn(r));
    const scored = candidates.map((r) => ({
      ...r,
      _pop: popCounts.get(r.id) || 0,
      recommend_reason: popCounts.get(r.id)
        ? "Popular with SousChef cooks"
        : `Crowd-pleasing ${(r.cuisines && r.cuisines[0]) || "Global"} dish`,
    }));

    scored.sort((a, b) => b._pop - a._pop || a.cooking_time - b.cooking_time);
    return scored.slice(0, n);
  }

  function getRecommendations(userId, n = 12, filterFn = null) {
    const uid = userId || getUserId();
    const { scores: userScores, actions: userActions } = getUserRecipeScores(uid);
    const onboarding = getOnboardingCuisines();

    const dislikedIds = new Set(
      [...userScores.entries()].filter(([, w]) => w < 0).map(([rid]) => rid)
    );
    const positiveIds = [...userScores.entries()]
      .filter(([, w]) => w > 0)
      .map(([rid]) => rid);

    // Cold start: if user has no positive interactions yet, use onboarding cuisines + Most Popular
    if (positiveIds.length === 0) {
      if (onboarding.length > 0) {
        const cuisinePicks = _recipes
          .filter((r) => !dislikedIds.has(r.id) && (!filterFn || filterFn(r)))
          .filter((r) => (r.cuisines || []).some((c) => onboarding.includes(c)))
          .map((r) => {
            const matched = (r.cuisines || []).find((c) => onboarding.includes(c));
            return {
              ...r,
              recommend_reason: `Based on your love of ${matched} food`,
            };
          });
        if (cuisinePicks.length >= n) return cuisinePicks.slice(0, n);
        const popular = getMostPopular(n * 2, filterFn).filter(
          (r) => !dislikedIds.has(r.id) && !cuisinePicks.some((c) => c.id === r.id)
        );
        return [...cuisinePicks, ...popular].slice(0, n);
      }
      return getMostPopular(n, filterFn).filter((r) => !dislikedIds.has(r.id));
    }

    const matrix = buildUserRecipeMatrix();
    const seenPositive = new Set(positiveIds);
    const candidates = _recipes.filter(
      (r) => !seenPositive.has(r.id) && !dislikedIds.has(r.id) && (!filterFn || filterFn(r))
    );

    const results = [];
    for (const cand of candidates) {
      let totalScore = 0;
      let bestSourceId = null;
      let bestContrib = -1;
      let bestIsCF = false;

      for (const srcId of positiveIds) {
        const w = userScores.get(srcId);
        const srcRecipe = _recipeById.get(srcId);
        if (!srcRecipe) continue;

        const cfSim = collaborativeCosine(srcId, cand.id, matrix);
        const cbSim = contentSimilarity(srcRecipe, cand);
        const blendedSim = cfSim * 0.65 + cbSim * 0.35;
        const contrib = blendedSim * w;

        if (contrib > 0) {
          totalScore += contrib;
          if (contrib > bestContrib) {
            bestContrib = contrib;
            bestSourceId = srcId;
            bestIsCF = cfSim > 0.15;
          }
        }
      }

      // Small boost for onboarding cuisine preferences
      if (onboarding.length > 0 && (cand.cuisines || []).some((c) => onboarding.includes(c))) {
        totalScore += 0.4;
      }

      if (totalScore > 0 && bestSourceId !== null) {
        const srcRecipe = _recipeById.get(bestSourceId);
        const srcAction = userActions.get(bestSourceId);
        const reason = bestIsCF
          ? `Popular with people who cooked ${srcRecipe.title}`
          : formatActionReason(srcAction, srcRecipe.title);

        results.push({
          ...cand,
          recommend_reason: reason,
          _score: totalScore,
        });
      }
    }

    results.sort((a, b) => b._score - a._score);

    // Ensure row is never empty by blending in Most Popular if needed
    if (results.length < n) {
      const existing = new Set(results.map((r) => r.id));
      const pop = getMostPopular(n * 2, filterFn).filter(
        (r) => !existing.has(r.id) && !seenPositive.has(r.id) && !dislikedIds.has(r.id)
      );
      results.push(...pop);
    }

    return results.slice(0, n);
  }

  function getBecauseYouRow(userId, n = 10, filterFn = null) {
    const uid = userId || getUserId();
    const interactions = getUserInteractions(uid)
      .filter((i) => i.weight >= 3 && _recipeById.has(i.recipeId))
      .sort((a, b) => b.weight - a.weight || b.timestamp - a.timestamp);

    if (!interactions.length) return null;

    const anchor = interactions[0];
    const anchorRecipe = _recipeById.get(anchor.recipeId);
    const { scores } = getUserRecipeScores(uid);
    const disliked = new Set([...scores.entries()].filter(([, w]) => w < 0).map(([rid]) => rid));

    const similar = getSimilarRecipes(anchor.recipeId, n + 4, (r) => !disliked.has(r.id) && (!filterFn || filterFn(r)));
    if (!similar.length) return null;

    const verb = anchor.type === "cooked" ? "cooked" : anchor.type === "like" ? "liked" : "saved";
    return {
      title: `Because you ${verb} ${anchorRecipe.title}`,
      recipes: similar.slice(0, n).map((r) => ({
        ...r,
        recommend_reason: `Because you ${verb} ${anchorRecipe.title}`,
      })),
    };
  }

  global.SousChefRecommender = {
    SIGNAL_WEIGHTS,
    init,
    getUserId,
    recordInteraction,
    getRecipeReaction,
    toggleReaction,
    getUserInteractions,
    getRecommendations,
    getSimilarRecipes,
    getMostPopular,
    getBecauseYouRow,
    getOnboardingCuisines,
    saveOnboardingCuisines,
    resetRecommendations,
  };
})(window);
