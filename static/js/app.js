const HISTORY_KEY = "souschef_cooking_history_v1";
const SAVED_KEY = "souschef_saved_dishes_v1";
const COMMENTS_KEY = "souschef_recipe_comments_v1";
const THEME_KEY = "souschef_theme_v1";
const A11Y_KEY = "souschef_a11y_v1";
const ONBOARDING_DISMISSED_KEY = "souschef_onboarding_dismissed_v1";
const TAB_VISITED_KEY = "souschef_tab_visited_v1";

const CUISINE_FLAG_CODE = {
  European: "eu",
  American: "us",
  Italian: "it",
  Mexican: "mx",
  French: "fr",
  Indian: "in",
  Chinese: "cn",
  Japanese: "jp",
  Thai: "th",
  Spanish: "es",
  British: "gb",
  Korean: "kr",
  Vietnamese: "vn",
  Greek: "gr",
  Moroccan: "ma",
  Persian: "ir",
};

const CUISINE_EMOJI = {
  All: "🍽️",
  Asian: "🥢",
  "Latin American": "🫔",
  "East Asian": "🥡",
  "Italian American": "🍝",
  Southern: "🍗",
  "Southeast Asian": "🍜",
  "South Asian": "🍛",
  "Middle Eastern": "🧆",
  African: "🍲",
  "North African": "🍲",
  Jewish: "🥯",
  "Tex-Mex": "🌮",
  "South American": "🌎",
  Caribbean: "🥥",
  "Cajun & Creole": "🥘",
  Mediterranean: "🫒",
  "Eastern European": "🥟",
  "Other Cuisines": "🌐",
};

function renderCuisineIcon(name) {
  const code = CUISINE_FLAG_CODE[name];
  if (code) {
    return `<img class="cuisine-flag" src="/static/img/flags/${code}.svg" alt="" aria-hidden="true" loading="lazy" />`;
  }
  const emoji = CUISINE_EMOJI[name] || "🍴";
  return `<span class="cuisine-emoji" aria-hidden="true">${emoji}</span>`;
}

const ICONS = {
  sun: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>`,
  moon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`,
  play: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="5 3 19 12 5 21 5 3"/></svg>`,
  pause: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>`,
  reset: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>`,
  check: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>`,
  checkCircle: `<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="var(--green)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>`,
  clock: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
  bookmark: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>`,
  bookmarkFilled: `<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>`,
  thumbDown: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 15v4a3 3 0 0 0 3 3l4-9V2H5.72a2 2 0 0 0-2 1.7l-1.38 9a2 2 0 0 0 2 2.3zm7-13h2.67A2.31 2.31 0 0 1 22 4v7a2.31 2.31 0 0 1-2.33 2H17"/></svg>`,
  thumbUp: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg>`,
  chevLeft: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="15 18 9 12 15 6"/></svg>`,
  chevRight: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="9 18 15 12 9 6"/></svg>`,
};

const JARGON_GLOSSARY = {
  sauté: "Cook quickly in a small amount of hot oil or butter while stirring.",
  simmer: "Cook in liquid just below a full boil (small, gentle bubbles).",
  "al dente": "Pasta cooked until tender, with a slight firm bite in the center.",
  whisk: "Beat rapidly with a fork or whisk to blend ingredients and add air.",
  fold: "Gently mix a light ingredient into a heavier one using a sweeping motion.",
  deglaze: "Add liquid to a hot pan and scrape up the flavorful browned bits.",
  blanch: "Boil briefly, then plunge into ice water to keep veggies bright and crisp.",
  braise: "Brown food first, then cook slowly in a covered pot with a little liquid.",
  sear: "Cook the surface of meat/fish at high heat to create a flavorful brown crust.",
  mince: "Chop into very tiny, fine pieces (common for garlic and herbs).",
  zest: "The colorful outer peel of citrus fruit (lemon/lime/orange), full of flavor.",
  reduce: "Boil or simmer a liquid uncovered to evaporate water and thicken flavor.",
  knead: "Press, fold, and stretch dough with your hands to develop texture.",
};

let state = {
  cuisine: "All",
  skill: "All",
  max_time: 0,
  sort: "popular",
  q: "",
  page: 1,
  recipes: [],
  hasMore: false,
};

let catalogRecipes = [];
let allCuisines = [];
let minorCuisineSet = new Set();
let heroRecipes = [];
let heroIndex = 0;
let activeRecipe = null;
let cookingSession = null;
let overallTimerInterval = null;
let stepTimerInterval = null;
let modalStack = [];
let selectedOnboardingCuisines = [];

const PLACEHOLDER_SVG =
  "data:image/svg+xml;charset=UTF-8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400"><rect width="300" height="400" fill="#25221f"/><text x="150" y="205" text-anchor="middle" fill="#b5ada4" font-family="sans-serif" font-size="16">SousChef Recipe</text></svg>`
  );

// ---------------- Announcements & Toasts ----------------
function announce(message) {
  const sr = document.getElementById("srAnnouncer");
  if (sr) {
    sr.textContent = "";
    requestAnimationFrame(() => {
      sr.textContent = message;
    });
  }
}

let activeToastTimer = null;

function showToast(message, options = {}) {
  const badge = options.badge || "info";
  const defaultTitles = {
    like: "Taste Profile Updated",
    dislike: "Feed Adjusted",
    save: "Cookbook Updated",
    cooked: "Dish Completed",
    comment: "Cook's Note Posted",
    info: "SousChef",
  };
  const title = options.title || defaultTitles[badge] || "SousChef";
  const badgeIcons = {
    like: ICONS.thumbUp,
    dislike: ICONS.thumbDown,
    save: ICONS.bookmarkFilled,
    cooked: ICONS.check,
    comment: ICONS.check,
    info: ICONS.check,
  };

  announce(`${title}: ${message}`);
  const container = document.getElementById("toastContainer");
  if (!container) return;

  if (activeToastTimer) {
    clearTimeout(activeToastTimer);
    activeToastTimer = null;
  }
  container.innerHTML = "";

  const toast = document.createElement("div");
  toast.className = `toast toast-${badge}`;
  toast.innerHTML = `
    <span class="toast-badge" aria-hidden="true">${badgeIcons[badge] || ICONS.check}</span>
    <div class="toast-content">
      <span class="toast-title">${escapeHtml(title)}</span>
      <span class="toast-msg">${escapeHtml(message)}</span>
    </div>
  `;
  container.appendChild(toast);

  activeToastTimer = setTimeout(() => {
    toast.remove();
    activeToastTimer = null;
  }, 2800);
}

// ---------------- Theme & Accessibility Settings ----------------
function initTheme() {
  const saved = localStorage.getItem(THEME_KEY) || "light";
  applyTheme(saved);
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem(THEME_KEY, theme);
  const btn = document.getElementById("themeToggleBtn");
  if (btn) {
    btn.innerHTML = theme === "dark" ? ICONS.sun : ICONS.moon;
    btn.setAttribute("aria-pressed", String(theme === "dark"));
  }
}

function toggleTheme() {
  const current = document.documentElement.getAttribute("data-theme") || "dark";
  const next = current === "dark" ? "light" : "dark";
  applyTheme(next);
  showToast(`Switched to ${next} theme`);
}

function prefersReducedMotion() {
  const sysReduce =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  return sysReduce || Boolean(getA11ySettings().reduceMotion);
}

function getA11ySettings() {
  try {
    return {
      textSize: "normal",
      highContrast: false,
      reduceMotion: false,
      dyslexiaFont: false,
      ...JSON.parse(localStorage.getItem(A11Y_KEY) || "{}"),
    };
  } catch {
    return { textSize: "normal", highContrast: false, reduceMotion: false, dyslexiaFont: false };
  }
}

function applyA11ySettings() {
  const s = getA11ySettings();
  const root = document.documentElement;
  root.setAttribute("data-text-size", s.textSize);
  root.setAttribute("data-high-contrast", String(Boolean(s.highContrast)));
  root.setAttribute("data-reduce-motion", String(Boolean(s.reduceMotion)));
  root.setAttribute("data-dyslexia-font", String(Boolean(s.dyslexiaFont)));

  document.querySelectorAll("[data-text-size]").forEach((btn) => {
    const active = btn.dataset.textSize === s.textSize;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
  });

  const syncToggle = (id, val) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.setAttribute("aria-pressed", String(Boolean(val)));
    el.textContent = val ? "On" : "Off";
    el.classList.toggle("btn-primary", Boolean(val));
    el.classList.toggle("btn-outline", !val);
  };
  syncToggle("a11yContrastToggle", s.highContrast);
  syncToggle("a11yMotionToggle", s.reduceMotion);
  syncToggle("a11yDyslexiaToggle", s.dyslexiaFont);
}

function setA11yTextSize(size) {
  const s = getA11ySettings();
  s.textSize = size;
  localStorage.setItem(A11Y_KEY, JSON.stringify(s));
  applyA11ySettings();
  showToast(`Text size set to ${size}`);
}

function toggleA11ySetting(key) {
  const s = getA11ySettings();
  s[key] = !s[key];
  localStorage.setItem(A11Y_KEY, JSON.stringify(s));
  applyA11ySettings();
  showToast("Accessibility preference updated");
}

function openA11yModal(triggerEl) {
  applyA11ySettings();
  openModal("a11yModal", triggerEl);
}

function closeA11yModal() {
  closeModal("a11yModal");
}

// ---------------- Accessible Modal & Focus Trap Manager ----------------
function getFocusableElements(container) {
  return Array.from(
    container.querySelectorAll(
      'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )
  ).filter((el) => !el.classList.contains("hidden") && el.offsetParent !== null);
}

function openModal(modalId, triggerEl = null, initialFocusSelector = null) {
  const modal = document.getElementById(modalId);
  if (!modal) return;
  const opener = triggerEl || document.activeElement;
  modal.classList.remove("hidden");
  modal.setAttribute("aria-hidden", "false");
  modalStack = modalStack.filter((m) => m.id !== modalId);
  modalStack.push({ id: modalId, opener });

  requestAnimationFrame(() => {
    const target = initialFocusSelector
      ? modal.querySelector(initialFocusSelector)
      : modal.querySelector(".modal-close") || getFocusableElements(modal)[0];
    if (target) target.focus();
  });
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (!modal || modal.classList.contains("hidden")) return;
  modal.classList.add("hidden");
  modal.setAttribute("aria-hidden", "true");
  const idx = modalStack.findIndex((m) => m.id === modalId);
  let opener = null;
  if (idx !== -1) {
    opener = modalStack[idx].opener;
    modalStack.splice(idx, 1);
  }
  if (opener && typeof opener.focus === "function") {
    opener.focus();
  }
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (modalStack.length > 0) {
      const top = modalStack[modalStack.length - 1];
      if (top.id === "recipeModal") closeRecipeModal();
      else if (top.id === "aiChefModal") closeAIChefModal();
      else if (top.id === "savedModal") closeSavedModal();
      else if (top.id === "historyModal") closeHistoryModal();
      else if (top.id === "a11yModal") closeA11yModal();
      return;
    }
    const sidebar = document.getElementById("cuisineSidebar");
    if (sidebar && sidebar.classList.contains("open")) {
      closeMobileSidebar();
      return;
    }
  }

  // Focus trap inside top-most modal
  if (e.key === "Tab" && modalStack.length > 0) {
    const topModal = document.getElementById(modalStack[modalStack.length - 1].id);
    if (!topModal) return;
    const focusables = getFocusableElements(topModal);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  // "/" shortcut focuses search when not inside an input/textarea
  if (
    e.key === "/" &&
    modalStack.length === 0 &&
    !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)
  ) {
    e.preventDefault();
    const searchInput = document.getElementById("searchInput");
    if (searchInput) searchInput.focus();
  }
});

// ---------------- LocalStorage History & Saved ----------------
function getHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveHistory(items) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
  updateHistoryBadges();
}

function updateHistoryBadges() {
  const badge = document.getElementById("historyCountBadge");
  if (badge) badge.textContent = getHistory().length;
}

function clearCookingHistory() {
  localStorage.removeItem(HISTORY_KEY);
  updateHistoryBadges();
  renderHistoryList();
  refreshDiscoveryExperience();
  showToast("Cooking history cleared");
}

function getDishSaveKey(dish) {
  if (!dish) return "";
  return dish.id !== undefined && dish.id >= 0 ? `id_${dish.id}` : `custom_${dish.title}`;
}

function getSavedDishes() {
  try {
    return JSON.parse(localStorage.getItem(SAVED_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveDishesList(items) {
  localStorage.setItem(SAVED_KEY, JSON.stringify(items));
  updateSavedBadge();
}

function updateSavedBadge() {
  const badge = document.getElementById("savedCountBadge");
  if (badge) badge.textContent = getSavedDishes().length;
}

function isDishSaved(dish) {
  const key = getDishSaveKey(dish);
  return getSavedDishes().some((d) => getDishSaveKey(d) === key);
}

function toggleSaveDish(dish, btnEl) {
  const key = getDishSaveKey(dish);
  let saved = getSavedDishes();
  const exists = saved.some((d) => getDishSaveKey(d) === key);
  if (exists) {
    saved = saved.filter((d) => getDishSaveKey(d) !== key);
  } else {
    saved.unshift(dish);
    if (dish.id !== undefined && dish.id >= 0) {
      SousChefRecommender.recordInteraction(SousChefRecommender.getUserId(), dish.id, "save");
    }
  }
  saveDishesList(saved);
  const nowSaved = !exists;

  const btn = btnEl;
  const saveKey = getDishSaveKey(dish);
  syncCardSaveButtons(dish, nowSaved, btn);

  if (!document.getElementById("savedModal").classList.contains("hidden")) {
    renderSavedList();
  }
  showToast(
    nowSaved ? `"${dish.title}" saved to your cookbook` : `Removed "${dish.title}" from Saved`,
    {
      badge: "save",
      title: nowSaved ? "Saved to Cookbook" : "Removed from Cookbook",
    }
  );
}

function renderSaveIconLayers(saved) {
  return `<span class="icon-swap-wrap" aria-hidden="true">
    <span class="icon-swap-layer ${saved ? "is-hidden" : ""}">${ICONS.bookmark}</span>
    <span class="icon-swap-layer ${saved ? "" : "is-hidden"}">${ICONS.bookmarkFilled}</span>
  </span>`;
}

function syncCardSaveButtons(dish, nowSaved, clickedBtn = null) {
  const key = getDishSaveKey(dish);
  if (dish.id !== undefined && dish.id >= 0) {
    document.querySelectorAll(`.recipe-card[data-recipe-id="${dish.id}"] .save-card-btn`).forEach((b) => {
      b.classList.toggle("saved", nowSaved);
      b.setAttribute("aria-pressed", String(nowSaved));
      b.innerHTML = renderSaveIconLayers(nowSaved);
      if (b === clickedBtn) {
        b.classList.remove("pop");
        void b.offsetWidth;
        b.classList.add("pop");
        setTimeout(() => b.classList.remove("pop"), 180);
      }
    });
  }
  const detailBtn = document.getElementById("detailSaveBtn");
  if (detailBtn && activeRecipe && getDishSaveKey(activeRecipe) === key) {
    detailBtn.classList.toggle("saved", nowSaved);
    detailBtn.setAttribute("aria-pressed", String(nowSaved));
    detailBtn.innerHTML = `${renderSaveIconLayers(nowSaved)} <span>${nowSaved ? "Saved" : "Save"}</span>`;
  }
  if (clickedBtn && !clickedBtn.classList.contains("card-action-btn") && clickedBtn !== detailBtn) {
    clickedBtn.classList.toggle("saved", nowSaved);
    clickedBtn.setAttribute("aria-pressed", String(nowSaved));
    clickedBtn.innerHTML = `${renderSaveIconLayers(nowSaved)} <span>${nowSaved ? "Saved" : "Save"}</span>`;
  }
}

function clearSavedDishes() {
  localStorage.removeItem(SAVED_KEY);
  updateSavedBadge();
  renderSavedList();
  showToast("Saved dishes cleared");
}

function openSavedModal(triggerEl) {
  renderSavedList();
  openModal("savedModal", triggerEl);
}

function closeSavedModal() {
  closeModal("savedModal");
}

function renderSavedList() {
  const list = document.getElementById("savedList");
  const saved = getSavedDishes();
  if (!saved.length) {
    list.innerHTML = `<p class="section-sub" style="padding: 18px 0;">No saved dishes yet. Click the bookmark icon on any recipe to save it for later.</p>`;
    return;
  }
  list.innerHTML = "";
  saved.forEach((d, idx) => {
    const cuisine = (d.cuisines && d.cuisines[0]) || "Global";
    const row = document.createElement("div");
    row.className = "history-item";
    row.tabIndex = 0;
    row.setAttribute("role", "button");
    row.onclick = () => {
      closeSavedModal();
      openDishObject(saved[idx]);
    };
    row.onkeydown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        closeSavedModal();
        openDishObject(saved[idx]);
      }
    };
    row.innerHTML = `
      <img src="${d.image_url}" alt="${escapeHtml(d.title)}, ${escapeHtml(cuisine)} dish" />
      <div style="flex: 1;">
        <div style="font-weight: 700;">${escapeHtml(d.title)}</div>
        <div style="font-size: 0.82rem; color: var(--text-muted);">
          ${escapeHtml(cuisine)} • ${d.cooking_time} min ${d.is_custom ? "• SousChef AI Custom" : ""}
        </div>
      </div>
      <button type="button" class="btn btn-ghost btn-sm" onclick="event.stopPropagation(); toggleSaveDish(getSavedDishes()[${idx}], null); renderSavedList();">Remove</button>
    `;
    list.appendChild(row);
  });
}

// ---------------- Init & URL Sync ----------------
document.addEventListener("DOMContentLoaded", async () => {
  initTheme();
  applyA11ySettings();

  if (!sessionStorage.getItem(TAB_VISITED_KEY)) {
    sessionStorage.setItem(TAB_VISITED_KEY, "1");
    if (!prefersReducedMotion()) {
      document.documentElement.classList.add("wordmark-intro");
      setTimeout(() => document.documentElement.classList.remove("wordmark-intro"), 420);
    }
  }

  updateHistoryBadges();
  updateSavedBadge();
  bindNavbarAndFilters();
  readUrlState();

  try {
    const [metaRes, catalogRes] = await Promise.all([
      fetch("/api/meta"),
      fetch("/api/catalog"),
    ]);
    const metaData = await metaRes.json();
    const catalogData = await catalogRes.json();

    catalogRecipes = catalogData.recipes || [];
    allCuisines = metaData.cuisines || [];
    minorCuisineSet = new Set(metaData.minor_cuisines || []);
    SousChefRecommender.init(catalogRecipes);

    buildCuisineSidebar(metaData.total_recipes || catalogRecipes.length);
    renderOnboardingIfNeeded();
    refreshDiscoveryExperience({ reason: "initial" });
    loadRecipes(true, { reason: "initial" });
  } catch (err) {
    console.error("Failed to initialize SousChef catalog:", err);
  }
});

window.addEventListener("popstate", () => {
  readUrlState();
  updateSidebarActiveState();
  triggerCuisineClipReveal();
  refreshDiscoveryExperience({ reason: "cuisine" });
  loadRecipes(true, { reason: "cuisine" });
});

function readUrlState() {
  const params = new URLSearchParams(window.location.search);
  state.cuisine = params.get("cuisine") || "All";
}

function updateCuisineUrl(cuisine) {
  const url = new URL(window.location.href);
  if (!cuisine || cuisine === "All") url.searchParams.delete("cuisine");
  else url.searchParams.set("cuisine", cuisine);
  window.history.pushState({ cuisine }, "", url.toString());
}

// ---------------- Navbar, Sidebar & Live Search ----------------
function bindNavbarAndFilters() {
  const navbar = document.getElementById("topNavbar");
  window.addEventListener(
    "scroll",
    () => {
      if (navbar) navbar.classList.toggle("scrolled", window.scrollY > 12);
    },
    { passive: true }
  );

  // Desktop sidebar collapse
  const collapseBtn = document.getElementById("sidebarCollapseBtn");
  const sidebar = document.getElementById("cuisineSidebar");
  if (collapseBtn && sidebar) {
    collapseBtn.addEventListener("click", () => {
      const collapsed = sidebar.classList.toggle("collapsed");
      collapseBtn.setAttribute("aria-expanded", String(!collapsed));
    });
  }

  // Mobile drawer open
  const mobileBtn = document.getElementById("mobileCuisinesBtn");
  if (mobileBtn) {
    mobileBtn.addEventListener("click", openMobileSidebar);
  }

  // Search input + live suggestions
  const searchInput = document.getElementById("searchInput");
  const clearBtn = document.getElementById("clearSearchBtn");
  const suggestionsEl = document.getElementById("searchSuggestions");
  let debounceTimer = null;
  let activeSuggestionIdx = -1;

  const runSearch = (query) => {
    closeSuggestedDishesView();
    state.q = query;
    loadRecipes(true);
    const browse = document.getElementById("browseSection");
    if (query && browse) {
      browse.scrollIntoView({ behavior: getA11ySettings().reduceMotion ? "auto" : "smooth", block: "start" });
    }
  };

  const hideSuggestions = () => {
    suggestionsEl.classList.add("hidden");
    searchInput.setAttribute("aria-expanded", "false");
    searchInput.setAttribute("aria-activedescendant", "");
    activeSuggestionIdx = -1;
  };

  const renderSuggestions = (query) => {
    const q = query.trim().toLowerCase();
    if (!q || !catalogRecipes.length) {
      hideSuggestions();
      return;
    }

    const cuisineMatches = allCuisines
      .filter((c) => c.name.toLowerCase().includes(q))
      .slice(0, 4)
      .map((c) => ({ type: "cuisine", label: c.name, sub: `${c.count} recipes` }));

    const recipeMatches = catalogRecipes
      .filter((r) => r.title.toLowerCase().includes(q))
      .slice(0, 6)
      .map((r) => ({ type: "recipe", id: r.id, label: r.title, sub: (r.cuisines && r.cuisines[0]) || "Global" }));

    const items = [...cuisineMatches, ...recipeMatches];
    if (!items.length) {
      hideSuggestions();
      return;
    }

    suggestionsEl.innerHTML = "";
    items.forEach((item, idx) => {
      const li = document.createElement("li");
      li.id = `search-opt-${idx}`;
      li.role = "option";
      li.className = "search-suggestion-item";
      li.setAttribute("aria-selected", "false");
      li.innerHTML = `
        <span>${escapeHtml(item.label)} <small style="color:var(--text-muted);">(${escapeHtml(item.sub)})</small></span>
        <span class="suggestion-type-badge">${item.type === "cuisine" ? "Cuisine" : "Recipe"}</span>
      `;
      li.addEventListener("mousedown", (e) => {
        e.preventDefault();
        selectSuggestion(item);
      });
      suggestionsEl.appendChild(li);
    });

    suggestionsEl.classList.remove("hidden");
    searchInput.setAttribute("aria-expanded", "true");
    activeSuggestionIdx = -1;
  };

  const selectSuggestion = (item) => {
    hideSuggestions();
    if (item.type === "cuisine") {
      searchInput.value = "";
      clearBtn.classList.add("hidden");
      state.q = "";
      selectCuisine(item.label);
    } else {
      openRecipeModal(item.id, searchInput);
    }
  };

  searchInput.addEventListener("input", () => {
    clearBtn.classList.toggle("hidden", !searchInput.value);
    renderSuggestions(searchInput.value);
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      runSearch(searchInput.value.trim());
    }, 220);
  });

  searchInput.addEventListener("keydown", (e) => {
    const options = Array.from(suggestionsEl.querySelectorAll('[role="option"]'));
    if (e.key === "ArrowDown" && options.length) {
      e.preventDefault();
      activeSuggestionIdx = (activeSuggestionIdx + 1) % options.length;
      options.forEach((o, i) => o.setAttribute("aria-selected", String(i === activeSuggestionIdx)));
      searchInput.setAttribute("aria-activedescendant", options[activeSuggestionIdx].id);
    } else if (e.key === "ArrowUp" && options.length) {
      e.preventDefault();
      activeSuggestionIdx = (activeSuggestionIdx - 1 + options.length) % options.length;
      options.forEach((o, i) => o.setAttribute("aria-selected", String(i === activeSuggestionIdx)));
      searchInput.setAttribute("aria-activedescendant", options[activeSuggestionIdx].id);
    } else if (e.key === "Enter") {
      e.preventDefault();
      clearTimeout(debounceTimer);
      if (activeSuggestionIdx >= 0 && options[activeSuggestionIdx]) {
        options[activeSuggestionIdx].dispatchEvent(new MouseEvent("mousedown"));
      } else {
        hideSuggestions();
        runSearch(searchInput.value.trim());
      }
    } else if (e.key === "Escape") {
      hideSuggestions();
    }
  });

  searchInput.addEventListener("blur", () => {
    setTimeout(hideSuggestions, 150);
  });

  clearBtn.addEventListener("click", () => {
    clearTimeout(debounceTimer);
    searchInput.value = "";
    clearBtn.classList.add("hidden");
    hideSuggestions();
    runSearch("");
    searchInput.focus();
  });

  document.querySelectorAll("#skillChips .chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#skillChips .chip").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-pressed", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-pressed", "true");
      state.skill = btn.dataset.skill;
      renderActiveFiltersBar();
      loadRecipes(true);
    });
  });

  document.getElementById("timeSelect").addEventListener("change", (e) => {
    state.max_time = parseInt(e.target.value, 10) || 0;
    renderActiveFiltersBar();
    loadRecipes(true);
  });

  document.getElementById("sortSelect").addEventListener("change", (e) => {
    state.sort = e.target.value;
    renderActiveFiltersBar();
    loadRecipes(true);
  });

  const filtersToggle = document.getElementById("mobileFiltersToggle");
  const filtersPanel = document.getElementById("browseFiltersPanel");
  if (filtersToggle && filtersPanel) {
    const syncMobileFilters = () => {
      const isMobile = window.innerWidth <= 720;
      const expanded = filtersToggle.getAttribute("aria-expanded") === "true";
      filtersPanel.classList.toggle("is-collapsed-mobile", isMobile && !expanded);
    };
    syncMobileFilters();
    window.addEventListener("resize", syncMobileFilters);
    filtersToggle.addEventListener("click", () => {
      const next = filtersToggle.getAttribute("aria-expanded") !== "true";
      filtersToggle.setAttribute("aria-expanded", String(next));
      syncMobileFilters();
    });
  }
  renderActiveFiltersBar();
}

function renderActiveFiltersBar() {
  const bar = document.getElementById("activeFiltersBar");
  const countBadge = document.getElementById("activeFiltersCount");
  if (!bar) return;

  const chips = [];
  if (state.cuisine && state.cuisine !== "All") {
    chips.push({ key: "cuisine", label: `Cuisine: ${state.cuisine}` });
  }
  if (state.skill && state.skill !== "All") {
    chips.push({ key: "skill", label: `Level: ${state.skill}` });
  }
  if (state.max_time > 0) {
    chips.push({ key: "max_time", label: `Under ${state.max_time} min` });
  }
  if (state.sort && state.sort !== "popular") {
    chips.push({ key: "sort", label: `Sort: ${state.sort}` });
  }
  if (state.q) {
    chips.push({ key: "q", label: `Search: "${state.q}"` });
  }

  if (countBadge) {
    countBadge.textContent = String(chips.length);
    countBadge.classList.toggle("hidden", chips.length === 0);
  }

  if (!chips.length) {
    bar.innerHTML = "";
    bar.classList.add("hidden");
    return;
  }

  bar.classList.remove("hidden");
  bar.innerHTML = chips
    .map(
      (c) =>
        `<button type="button" class="active-filter-pill" data-clear-filter="${c.key}" aria-label="Remove ${escapeHtml(c.label)} filter">${escapeHtml(c.label)} <span aria-hidden="true">×</span></button>`
    )
    .join("");

  bar.querySelectorAll("[data-clear-filter]").forEach((btn) => {
    btn.onclick = () => clearSingleFilter(btn.dataset.clearFilter);
  });
}

function clearSingleFilter(key) {
  if (key === "cuisine") {
    selectCuisine("All");
    return;
  }
  if (key === "skill") {
    state.skill = "All";
    document.querySelectorAll("#skillChips .chip").forEach((b) => {
      const active = b.dataset.skill === "All";
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
  } else if (key === "max_time") {
    state.max_time = 0;
    document.getElementById("timeSelect").value = "0";
  } else if (key === "sort") {
    state.sort = "popular";
    document.getElementById("sortSelect").value = "popular";
  } else if (key === "q") {
    state.q = "";
    document.getElementById("searchInput").value = "";
    document.getElementById("clearSearchBtn").classList.add("hidden");
  }
  renderActiveFiltersBar();
  loadRecipes(true);
}

function openMobileSidebar() {
  const sidebar = document.getElementById("cuisineSidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const btn = document.getElementById("mobileCuisinesBtn");
  sidebar.classList.add("open");
  backdrop.classList.remove("hidden");
  if (btn) btn.setAttribute("aria-expanded", "true");
  const closeBtn = document.getElementById("closeSidebarBtn");
  if (closeBtn) closeBtn.focus();
}

function closeMobileSidebar() {
  const sidebar = document.getElementById("cuisineSidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const btn = document.getElementById("mobileCuisinesBtn");
  sidebar.classList.remove("open");
  backdrop.classList.add("hidden");
  if (btn) {
    btn.setAttribute("aria-expanded", "false");
    btn.focus();
  }
}

function buildCuisineSidebar(totalRecipes) {
  const list = document.getElementById("cuisineList");
  if (!list) return;
  list.innerHTML = "";

  const items = [{ name: "All", count: totalRecipes }, ...allCuisines];
  items.forEach((c) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cuisine-item-btn";
    btn.dataset.cuisine = c.name;
    const isActive = state.cuisine === c.name;
    if (isActive) btn.setAttribute("aria-current", "page");

    btn.innerHTML = `
      <span class="cuisine-item-left">
        ${renderCuisineIcon(c.name)}
        <span class="cuisine-name">${escapeHtml(c.name === "All" ? "All Cuisines" : c.name)}</span>
      </span>
    `;
    btn.addEventListener("click", () => {
      selectCuisine(c.name);
      if (window.innerWidth <= 1024) closeMobileSidebar();
    });
    li.appendChild(btn);
    list.appendChild(li);
  });
}

function updateSidebarActiveState() {
  document.querySelectorAll(".cuisine-item-btn").forEach((btn) => {
    if (btn.dataset.cuisine === state.cuisine) {
      btn.setAttribute("aria-current", "page");
    } else {
      btn.removeAttribute("aria-current");
    }
  });
}

function triggerCuisineClipReveal() {
  if (prefersReducedMotion()) return;
  const targets = [document.getElementById("discoveryRows"), document.getElementById("browseSection")];
  targets.forEach((el) => {
    if (!el) return;
    el.classList.remove("results-clip-reveal");
    void el.offsetWidth;
    el.classList.add("results-clip-reveal");
  });
}

function selectCuisine(cuisine) {
  closeSuggestedDishesView();
  state.cuisine = cuisine || "All";
  updateCuisineUrl(state.cuisine);
  updateSidebarActiveState();
  renderActiveFiltersBar();
  triggerCuisineClipReveal();
  refreshDiscoveryExperience({ reason: "cuisine" });
  loadRecipes(true, { reason: "cuisine" });
  announce(`Showing ${state.cuisine === "All" ? "all cuisines" : state.cuisine + " recipes"}`);
}

function resetToHome(e) {
  if (e) e.preventDefault();
  closeSuggestedDishesView();
  state = {
    cuisine: "All",
    skill: "All",
    max_time: 0,
    sort: "popular",
    q: "",
    page: 1,
    recipes: [],
    hasMore: false,
  };
  updateCuisineUrl("All");
  updateSidebarActiveState();
  document.getElementById("searchInput").value = "";
  document.getElementById("clearSearchBtn").classList.add("hidden");
  document.getElementById("timeSelect").value = "0";
  document.getElementById("sortSelect").value = "popular";
  document.querySelectorAll("#skillChips .chip").forEach((b) => {
    const active = b.dataset.skill === "All";
    b.classList.toggle("active", active);
    b.setAttribute("aria-pressed", String(active));
  });
  renderActiveFiltersBar();
  refreshDiscoveryExperience({ reason: "reset" });
  loadRecipes(true, { reason: "reset" });
}

// ---------------- Cold-Start Onboarding ----------------
function renderOnboardingIfNeeded() {
  const banner = document.getElementById("onboardingBanner");
  if (!banner) return;
  const uid = SousChefRecommender.getUserId();
  const hasInteractions = SousChefRecommender.getUserInteractions(uid).length > 0;
  const hasOnboarding = SousChefRecommender.getOnboardingCuisines().length > 0;
  const dismissed = localStorage.getItem(ONBOARDING_DISMISSED_KEY) === "true";

  if (hasInteractions || hasOnboarding || dismissed) {
    banner.classList.add("hidden");
    return;
  }

  const topCuisines = allCuisines.slice(0, 10).map((c) => c.name);
  const container = document.getElementById("onboardingChips");
  container.innerHTML = "";
  selectedOnboardingCuisines = [];

  topCuisines.forEach((name) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip";
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML = `${renderCuisineIcon(name)} <span>${escapeHtml(name)}</span>`;
    btn.onclick = () => {
      const idx = selectedOnboardingCuisines.indexOf(name);
      if (idx !== -1) {
        selectedOnboardingCuisines.splice(idx, 1);
      } else if (selectedOnboardingCuisines.length < 3) {
        selectedOnboardingCuisines.push(name);
      } else {
        showToast("You can pick up to 3 cuisines");
        return;
      }
      const isSelected = selectedOnboardingCuisines.includes(name);
      btn.setAttribute("aria-pressed", String(isSelected));
      btn.classList.toggle("active", isSelected);
      document.getElementById("onboardingCountLabel").textContent =
        `${selectedOnboardingCuisines.length} of 3 selected`;
      document.getElementById("saveOnboardingBtn").disabled = selectedOnboardingCuisines.length === 0;
    };
    container.appendChild(btn);
  });

  banner.classList.remove("hidden");
}

function applyOnboardingPicks() {
  if (!selectedOnboardingCuisines.length) return;
  SousChefRecommender.saveOnboardingCuisines(selectedOnboardingCuisines);
  document.getElementById("onboardingBanner").classList.add("hidden");
  refreshDiscoveryExperience();
  showToast("Recommendations personalized for your favorite cuisines!");
}

function dismissOnboarding() {
  localStorage.setItem(ONBOARDING_DISMISSED_KEY, "true");
  document.getElementById("onboardingBanner").classList.add("hidden");
}

function handleResetRecommendations() {
  SousChefRecommender.resetRecommendations(SousChefRecommender.getUserId());
  localStorage.removeItem(ONBOARDING_DISMISSED_KEY);
  renderOnboardingIfNeeded();
  refreshDiscoveryExperience();
  showToast("Recommendations reset");
}

function matchesSelectedCuisine(recipe, cuisine) {
  if (!cuisine || cuisine === "All") return true;
  const cuisines = recipe.cuisines || [];
  if (cuisine === "Other Cuisines") {
    return cuisines.some((c) => minorCuisineSet.has(c));
  }
  return cuisines.includes(cuisine);
}

// ---------------- Netflix-Style Hero & Discovery Rows ----------------
function refreshDiscoveryExperience(options = {}) {
  if (!catalogRecipes.length) return;
  const reason = options.reason || "refresh";
  const allowRowReveal = reason === "initial" && !prefersReducedMotion();

  const uid = SousChefRecommender.getUserId();
  const scopeFilter =
    state.cuisine && state.cuisine !== "All"
      ? (r) => matchesSelectedCuisine(r, state.cuisine)
      : null;

  // 1. Hero Banner (only update hero when not a silent Like/Save/Dislike refresh)
  if (reason !== "interaction") {
    const recPicks = SousChefRecommender.getRecommendations(uid, 5, scopeFilter);
    heroRecipes = recPicks.length ? recPicks : SousChefRecommender.getMostPopular(5, scopeFilter);
    heroIndex = 0;
    renderHeroBanner(false);
  }

  // 2. Horizontal Rows (build in DocumentFragment to prevent height collapse/shake)
  const prevScrollY = reason === "interaction" ? window.scrollY : null;
  const rowsContainer = document.getElementById("discoveryRows");
  rowsContainer.setAttribute("aria-busy", "true");

  const headingEl = document.getElementById("browseHeading");
  if (headingEl) {
    headingEl.textContent =
      state.cuisine === "All" ? "Browse All Recipes" : `All ${state.cuisine} Recipes`;
  }

  const rows = [];

  // Row 1: Recommended for You
  const recRow = SousChefRecommender.getRecommendations(uid, 12, scopeFilter);
  if (recRow.length) {
    rows.push({
      id: "row-recommended",
      title: state.cuisine === "All" ? "Recommended for You" : `Recommended in ${state.cuisine}`,
      recipes: recRow,
      isRecommended: true,
    });
  }

  // Row 2: Because you saved/cooked [Recipe]
  const becauseRow = SousChefRecommender.getBecauseYouRow(uid, 12, scopeFilter);
  if (becauseRow && becauseRow.recipes.length) {
    rows.push({
      id: "row-because",
      title: becauseRow.title,
      recipes: becauseRow.recipes,
      isRecommended: true,
    });
  }

  // Row 3: Most Popular (based on app users' interactions)
  const popRow = SousChefRecommender.getMostPopular(12, scopeFilter);
  if (popRow.length) {
    rows.push({
      id: "row-popular",
      title: "Most Popular on SousChef",
      recipes: popRow,
      isRecommended: false,
    });
  }

  // Row 4: Quick Meals (under 30 min)
  const quickRow = catalogRecipes
    .filter((r) => r.cooking_time <= 30 && (!scopeFilter || scopeFilter(r)))
    .slice(0, 12);
  if (quickRow.length) {
    rows.push({
      id: "row-quick",
      title: "Quick Meals (Under 30 Min)",
      recipes: quickRow,
      isRecommended: false,
    });
  }

  // Row 5: Beginner Friendly
  const beginnerRow = catalogRecipes
    .filter((r) => r.skill_level === "Absolute Beginner" && (!scopeFilter || scopeFilter(r)))
    .slice(0, 12);
  if (beginnerRow.length) {
    rows.push({
      id: "row-beginner",
      title: "Beginner Friendly",
      recipes: beginnerRow,
      isRecommended: false,
    });
  }

  // Row 6: Continue Browsing (from History)
  const historyItems = getHistory()
    .map((h) => catalogRecipes.find((r) => r.id === h.id))
    .filter((r) => r && (!scopeFilter || scopeFilter(r)));
  if (historyItems.length) {
    rows.push({
      id: "row-history",
      title: "Continue Browsing",
      recipes: historyItems.slice(0, 10),
      isRecommended: false,
    });
  }

  // Row 7+: Top Cuisine rows & New to Explore (when viewing All Cuisines)
  if (state.cuisine === "All") {
    const topCuisines = allCuisines.slice(0, 2).map((c) => c.name);
    topCuisines.forEach((cName, idx) => {
      const cRecipes = catalogRecipes.filter((r) => (r.cuisines || []).includes(cName)).slice(0, 12);
      if (cRecipes.length) {
        rows.push({
          id: `row-cuisine-${idx}`,
          title: `${cName} Favourites`,
          recipes: cRecipes,
          isRecommended: false,
        });
      }
    });

    const userCuisineSet = new Set(
      SousChefRecommender.getUserInteractions(uid)
        .flatMap((i) => (catalogRecipes.find((r) => r.id === i.recipeId)?.cuisines) || [])
    );
    const unseen = catalogRecipes.filter(
      (r) => !(r.cuisines || []).some((c) => userCuisineSet.has(c))
    );
    if (unseen.length) {
      const explorePool = unseen.slice(0, 40).sort(() => 0.5 - Math.random()).slice(0, 12);
      rows.push({
        id: "row-explore",
        title: "New to Explore",
        recipes: explorePool.map((r) => ({
          ...r,
          recommend_reason: `Discover ${(r.cuisines && r.cuisines[0]) || "Global"} cuisine`,
        })),
        isRecommended: false,
      });
    }
  }

  const frag = document.createDocumentFragment();
  rows.forEach((row) => {
    frag.appendChild(
      buildCarouselRow(row, {
        reveal: allowRowReveal,
      })
    );
  });
  rowsContainer.replaceChildren(frag);
  rowsContainer.setAttribute("aria-busy", "false");
  if (prevScrollY !== null) {
    window.scrollTo(0, prevScrollY);
  }
}

let heroRenderToken = 0;

function renderHeroBanner(direction = 0) {
  const skeleton = document.getElementById("heroSkeleton");
  const wrap = document.getElementById("heroContentWrap");
  if (!heroRecipes.length) {
    skeleton.classList.add("hidden");
    wrap.classList.add("hidden");
    return;
  }

  const token = ++heroRenderToken;
  const r = heroRecipes[heroIndex % heroRecipes.length];
  const cuisine = (r.cuisines && r.cuisines[0]) || "Global";
  const saved = isDishSaved(r);
  const timeLabel = `${r.time_estimated ? "~" : ""}${r.cooking_time} min`;
  const calLabel =
    typeof r.per_serving_calories === "number"
      ? `${r.per_serving_calories.toLocaleString()} kcal / serving`
      : null;
  const metaParts = [cuisine, timeLabel, r.skill_level || "Easy", calLabel].filter(Boolean);

  const existingStage = wrap.querySelector(".hero-photo-stage");
  const existingCopy = wrap.querySelector(".hero-copy-block");
  const shouldWipe = direction !== 0 && existingStage && !prefersReducedMotion();

  if (shouldWipe && existingCopy) {
    // Update copy with a subtle crossfade while keeping controls anchored
    existingCopy.classList.add("is-fading");
    existingCopy.innerHTML = `
      <div class="hero-cuisine-line">${escapeHtml(r.recommend_reason || cuisine)}</div>
      <h1 id="heroTitle">${escapeHtml(r.title)}</h1>
      <div class="hero-meta">${metaParts.map((p) => `<span>${escapeHtml(p)}</span>`).join('<span aria-hidden="true">·</span>')}</div>
      <p class="hero-desc">${escapeHtml(r.description || "Step-by-step guided cooking with built-in timers.")}</p>
    `;
    requestAnimationFrame(() => {
      if (token === heroRenderToken) existingCopy.classList.remove("is-fading");
    });

    const viewBtn = wrap.querySelector(".hero-view-btn");
    if (viewBtn) {
      viewBtn.onclick = () => openRecipeModal(r.id, viewBtn);
    }
    const saveBtn = wrap.querySelector(".hero-save-btn");
    if (saveBtn) {
      saveBtn.classList.toggle("saved", saved);
      saveBtn.setAttribute("aria-pressed", String(saved));
      saveBtn.innerHTML = `${renderSaveIconLayers(saved)} <span>${saved ? "Saved" : "Save"}</span>`;
      saveBtn.onclick = () => toggleSaveDish(heroRecipes[heroIndex % heroRecipes.length], saveBtn);
    }

    // Keep current photo in place while incoming photo loads, then wipe diagonally
    const incoming = new Image();
    incoming.alt = `${r.title}, ${cuisine} dish`;
    incoming.className = `hero-bg-img ${direction > 0 ? "hero-wipe-next" : "hero-wipe-prev"}`;
    const cleanupOlder = () => {
      if (token !== heroRenderToken) return;
      existingStage.querySelectorAll(".hero-bg-img").forEach((img) => {
        if (img !== incoming) img.remove();
      });
    };
    incoming.onload = () => {
      if (token !== heroRenderToken) return;
      const existingImgs = Array.from(existingStage.querySelectorAll(".hero-bg-img"));
      if (existingImgs.length > 1) {
        existingImgs.slice(0, -1).forEach((img) => img.remove());
      }
      existingStage.appendChild(incoming);
      incoming.addEventListener("animationend", cleanupOlder, { once: true });
      setTimeout(cleanupOlder, 320);
    };
    incoming.onerror = () => {
      if (token !== heroRenderToken) return;
      incoming.src = PLACEHOLDER_SVG;
      existingStage.appendChild(incoming);
      setTimeout(cleanupOlder, 320);
    };
    incoming.src = r.image_url;
    return;
  }

  wrap.innerHTML = `
    <div class="hero-inner">
      <div class="hero-copy-block">
        <div class="hero-cuisine-line">${escapeHtml(r.recommend_reason || cuisine)}</div>
        <h1 id="heroTitle">${escapeHtml(r.title)}</h1>
        <div class="hero-meta">${metaParts.map((p) => `<span>${escapeHtml(p)}</span>`).join('<span aria-hidden="true">·</span>')}</div>
        <p class="hero-desc">${escapeHtml(r.description || "Step-by-step guided cooking with built-in timers.")}</p>
      </div>
      <div class="hero-footer-bar">
        <div class="hero-actions">
          <button type="button" class="btn btn-primary btn-lg hero-view-btn" onclick="openRecipeModal(${r.id}, this)">
            ${ICONS.play} View Recipe
          </button>
          <button
            type="button"
            class="btn btn-outline btn-lg hero-save-btn ${saved ? "saved" : ""}"
            aria-pressed="${saved}"
            onclick="toggleSaveDish(heroRecipes[heroIndex % heroRecipes.length], this)"
          >
            ${renderSaveIconLayers(saved)} <span>${saved ? "Saved" : "Save"}</span>
          </button>
        </div>
        ${
          heroRecipes.length > 1
            ? `
          <div class="hero-nav-controls">
            <button type="button" class="hero-nav-btn" aria-label="Previous featured recipe" onclick="stepHero(-1)">
              ${ICONS.chevLeft}
            </button>
            <button type="button" class="hero-nav-btn" aria-label="Next featured recipe" onclick="stepHero(1)">
              ${ICONS.chevRight}
            </button>
          </div>`
            : ""
        }
      </div>
    </div>
    <div class="hero-photo-stage">
      <img
        src="${r.image_url}"
        alt="${escapeHtml(r.title)}, ${escapeHtml(cuisine)} dish"
        class="hero-bg-img"
      />
    </div>
  `;

  const heroImg = wrap.querySelector(".hero-bg-img");
  if (heroImg) {
    heroImg.onerror = () => {
      if (token === heroRenderToken) heroImg.src = PLACEHOLDER_SVG;
    };
  }

  skeleton.classList.add("hidden");
  wrap.classList.remove("hidden");
}

function stepHero(delta) {
  if (!heroRecipes.length) return;
  heroIndex = (heroIndex + delta + heroRecipes.length) % heroRecipes.length;
  renderHeroBanner(delta >= 0 ? 1 : -1);
}

function buildCarouselRow(row, options = {}) {
  const section = document.createElement("section");
  section.className = "row-section";
  if (options.reveal) section.classList.add("row-reveal");
  section.setAttribute("role", "region");
  section.setAttribute("aria-labelledby", `${row.id}-heading`);

  const header = document.createElement("div");
  header.className = "row-header";
  header.innerHTML = `
    <h2 id="${row.id}-heading">${escapeHtml(row.title)}</h2>
    <div class="row-arrows">
      <button type="button" class="btn btn-icon" aria-label="Scroll ${escapeHtml(row.title)} left">
        ${ICONS.chevLeft}
      </button>
      <button type="button" class="btn btn-icon" aria-label="Scroll ${escapeHtml(row.title)} right">
        ${ICONS.chevRight}
      </button>
    </div>
  `;

  const track = document.createElement("div");
  track.className = "carousel-track";
  track.setAttribute("tabindex", "0");
  track.setAttribute("aria-label", row.title);

  row.recipes.forEach((r) => {
    track.appendChild(renderRecipeCard(r, Boolean(r.recommend_reason), row.isRecommended));
  });

  const [prevBtn, nextBtn] = header.querySelectorAll("button");
  const updateArrowBounds = () => {
    const atStart = track.scrollLeft <= 2;
    const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    prevBtn.disabled = atStart;
    nextBtn.disabled = atEnd;
  };
  requestAnimationFrame(updateArrowBounds);
  track.addEventListener("scroll", updateArrowBounds, { passive: true });

  prevBtn.onclick = () => {
    track.scrollBy({ left: -660, behavior: prefersReducedMotion() ? "auto" : "smooth" });
  };
  nextBtn.onclick = () => {
    track.scrollBy({ left: 660, behavior: prefersReducedMotion() ? "auto" : "smooth" });
  };

  track.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") {
      e.preventDefault();
      track.scrollBy({ left: 340, behavior: prefersReducedMotion() ? "auto" : "smooth" });
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      track.scrollBy({ left: -340, behavior: prefersReducedMotion() ? "auto" : "smooth" });
    }
  });

  section.appendChild(header);
  section.appendChild(track);
  return section;
}

// ---------------- Recipe Cards ----------------
function renderRecipeCard(r, showReason = false, allowNotInterested = false) {
  const card = document.createElement("article");
  card.className = "recipe-card";
  card.dataset.recipeId = String(r.id);

  const cuisineLabel = (r.cuisines && r.cuisines[0]) || "Global";
  const timePrefix = r.time_estimated ? "~" : "";
  const saved = isDishSaved(r);
  const uid = SousChefRecommender.getUserId();
  const reaction = r.id >= 0 ? SousChefRecommender.getRecipeReaction(uid, r.id) : null;
  const isLiked = reaction === "like";
  const isDisliked = reaction === "not_interested";

  card.innerHTML = `
    <div class="card-media-wrap">
      <img
        src="${r.image_url}"
        alt="${escapeHtml(r.title)}, ${escapeHtml(cuisineLabel)} dish"
        class="card-img"
        loading="lazy"
        decoding="async"
        width="320"
        height="240"
        onerror="this.src='${PLACEHOLDER_SVG}'"
      />
      <button
        type="button"
        class="card-open-trigger"
        aria-label="Open ${escapeHtml(r.title)}, ${escapeHtml(cuisineLabel)} dish, ${r.cooking_time} minutes"
      ></button>
      <div class="card-save-corner">
        <button
          type="button"
          class="card-action-btn save-card-btn ${saved ? "saved" : ""}"
          title="Save ${escapeHtml(r.title)}"
          aria-label="Save ${escapeHtml(r.title)}"
          aria-pressed="${saved}"
        >
          ${renderSaveIconLayers(saved)}
        </button>
      </div>
    </div>
    <div class="card-body">
      ${
        showReason && r.recommend_reason
          ? `<div class="card-reason">${escapeHtml(r.recommend_reason)}</div>`
          : ""
      }
      <button type="button" class="card-title-btn">
        ${escapeHtml(r.title)}
      </button>
      <div class="card-meta-row">
        <span>${escapeHtml(cuisineLabel)}</span>
        <span aria-hidden="true">·</span>
        <span>${timePrefix}${r.cooking_time} min</span>
        ${
          typeof r.per_serving_calories === "number"
            ? `<span aria-hidden="true">·</span><span>${r.per_serving_calories.toLocaleString()} kcal</span>`
            : ""
        }
      </div>
      ${
        r.id >= 0
          ? `<div class="card-reaction-row">
               <button type="button" class="card-react-btn like-card-btn ${isLiked ? "liked" : ""}" title="Like ${escapeHtml(r.title)}" aria-label="Like ${escapeHtml(r.title)}" aria-pressed="${isLiked}">
                 ${ICONS.thumbUp} <span>Like</span>
               </button>
               <button type="button" class="card-react-btn not-interested-btn ${isDisliked ? "active" : ""}" title="Dislike ${escapeHtml(r.title)}" aria-label="Dislike ${escapeHtml(r.title)}" aria-pressed="${isDisliked}">
                 ${ICONS.thumbDown} <span>Dislike</span>
               </button>
             </div>`
          : ""
      }
    </div>
  `;

  const imgEl = card.querySelector(".card-img");
  if (imgEl) {
    if (imgEl.complete && imgEl.naturalWidth > 0) {
      imgEl.classList.add("card-img-ready");
    } else if (!prefersReducedMotion()) {
      imgEl.classList.add("card-img-pending");
      imgEl.addEventListener(
        "load",
        () => {
          imgEl.classList.remove("card-img-pending");
          imgEl.classList.add("card-img-ready");
        },
        { once: true }
      );
      imgEl.addEventListener(
        "error",
        () => {
          imgEl.classList.remove("card-img-pending");
          imgEl.classList.add("card-img-ready");
        },
        { once: true }
      );
    }
  }

  const openTrigger = card.querySelector(".card-open-trigger");
  const titleTrigger = card.querySelector(".card-title-btn");
  const handleOpen = (btn) => {
    if (r.is_custom || r.id < 0) openDishObject(r, btn);
    else openRecipeModal(r.id, btn);
  };
  if (openTrigger) openTrigger.onclick = () => handleOpen(openTrigger);
  if (titleTrigger) titleTrigger.onclick = () => handleOpen(titleTrigger);

  const saveBtn = card.querySelector(".save-card-btn");
  saveBtn.onclick = (e) => {
    e.stopPropagation();
    toggleSaveDish(r, saveBtn);
  };

  const likeBtn = card.querySelector(".like-card-btn");
  if (likeBtn) {
    likeBtn.onclick = (e) => {
      e.stopPropagation();
      const next = SousChefRecommender.toggleReaction(SousChefRecommender.getUserId(), r.id, "like");
      syncCardReactionButtons(r.id, likeBtn);
      showToast(
        next === "like"
          ? `More dishes like "${r.title}" will appear in your feed`
          : `Removed like for "${r.title}"`,
        {
          badge: "like",
          title: next === "like" ? "Taste Profile Updated" : "Like Removed",
        }
      );
    };
  }

  const notIntBtn = card.querySelector(".not-interested-btn");
  if (notIntBtn) {
    notIntBtn.onclick = (e) => {
      e.stopPropagation();
      const next = SousChefRecommender.toggleReaction(SousChefRecommender.getUserId(), r.id, "not_interested");
      syncCardReactionButtons(r.id, notIntBtn);
      showToast(
        next === "not_interested"
          ? `We'll show fewer dishes like "${r.title}"`
          : `Removed dislike for "${r.title}"`,
        {
          badge: "dislike",
          title: next === "not_interested" ? "Feed Adjusted" : "Dislike Removed",
        }
      );
    };
  }

  return card;
}

function syncCardReactionButtons(recipeId, clickedBtn = null) {
  const reaction = SousChefRecommender.getRecipeReaction(SousChefRecommender.getUserId(), recipeId);
  const isLiked = reaction === "like";
  const isDisliked = reaction === "not_interested";
  document.querySelectorAll(`.recipe-card[data-recipe-id="${recipeId}"]`).forEach((card) => {
    const likeBtn = card.querySelector(".like-card-btn");
    const dislikeBtn = card.querySelector(".not-interested-btn");
    if (likeBtn) {
      likeBtn.classList.toggle("liked", isLiked);
      likeBtn.setAttribute("aria-pressed", String(isLiked));
      if (likeBtn === clickedBtn && !prefersReducedMotion()) {
        likeBtn.classList.remove("pop");
        void likeBtn.offsetWidth;
        likeBtn.classList.add("pop");
        setTimeout(() => likeBtn.classList.remove("pop"), 180);
      }
    }
    if (dislikeBtn) {
      dislikeBtn.classList.toggle("active", isDisliked);
      dislikeBtn.setAttribute("aria-pressed", String(isDisliked));
      if (dislikeBtn === clickedBtn && !prefersReducedMotion()) {
        dislikeBtn.classList.remove("pop");
        void dislikeBtn.offsetWidth;
        dislikeBtn.classList.add("pop");
        setTimeout(() => dislikeBtn.classList.remove("pop"), 180);
      }
    }
  });
}

// ---------------- Browse All Grid ----------------
let recipeRequestId = 0;
let recipeAbortController = null;

function renderBrowseSkeletons(grid, count = 6) {
  grid.innerHTML = Array.from({ length: count })
    .map(
      () => `
      <div class="skeleton skeleton-card" aria-hidden="true">
        <div class="skeleton-card-actions">
          <div class="skeleton-circle"></div>
          <div class="skeleton-circle"></div>
        </div>
        <div class="skeleton-line w-40"></div>
        <div class="skeleton-line w-75"></div>
      </div>`
    )
    .join("");
}

async function loadRecipes(reset = false, options = {}) {
  const reqId = ++recipeRequestId;
  if (recipeAbortController) recipeAbortController.abort();
  recipeAbortController = new AbortController();

  if (reset) {
    state.page = 1;
    state.recipes = [];
  }

  const grid = document.getElementById("recipeGrid");
  let skeletonTimer = null;
  if (reset && grid) {
    grid.setAttribute("aria-busy", "true");
    skeletonTimer = setTimeout(() => {
      if (reqId === recipeRequestId) {
        renderBrowseSkeletons(grid, 6);
      }
    }, 150);
  }

  const params = new URLSearchParams({
    q: state.q,
    cuisine: state.cuisine,
    skill: state.skill,
    max_time: state.max_time,
    sort: state.sort,
    page: state.page,
    limit: 12,
  });

  try {
    const res = await fetch(`/api/recipes?${params.toString()}`, {
      signal: recipeAbortController.signal,
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (reqId !== recipeRequestId) return;
    if (skeletonTimer) clearTimeout(skeletonTimer);

    state.recipes = reset ? data.recipes : [...state.recipes, ...data.recipes];
    state.hasMore = data.has_more;

    const statusEl = document.getElementById("recipeResultsStatus");
    if (statusEl) {
      if (state.q) {
        statusEl.textContent = `Found ${data.total} recipe${data.total === 1 ? "" : "s"} for "${state.q}"`;
        statusEl.classList.remove("hidden");
      } else {
        statusEl.textContent = `${data.total} recipes available`;
        statusEl.classList.remove("hidden");
      }
    }

    if (reset) {
      grid.innerHTML = "";
      if (!prefersReducedMotion() && options.reason !== "cuisine") {
        grid.classList.remove("grid-reveal");
        void grid.offsetWidth;
        grid.classList.add("grid-reveal");
      }
    }

    if (reset && data.recipes.length === 0) {
      grid.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; padding: 36px 16px; color: var(--text-muted);">
          <p style="font-size: 1rem; margin-bottom: 12px;">No recipes matched your current search or filters.</p>
          <button type="button" class="btn btn-outline btn-sm" onclick="resetToHome()">Reset Filters</button>
        </div>
      `;
    } else {
      data.recipes.forEach((r) => {
        grid.appendChild(renderRecipeCard(r, false, false));
      });
    }

    grid.setAttribute("aria-busy", "false");
    document.getElementById("loadMoreBtn").classList.toggle("hidden", !state.hasMore);
  } catch (err) {
    if (skeletonTimer) clearTimeout(skeletonTimer);
    if (err.name === "AbortError" || reqId !== recipeRequestId) return;
    if (grid) {
      grid.setAttribute("aria-busy", "false");
      if (reset) {
        grid.innerHTML = `
          <div style="grid-column: 1 / -1; text-align: center; padding: 36px 16px; color: var(--text-muted);">
            <p style="font-size: 1rem; margin-bottom: 12px;">Could not load recipes right now.</p>
            <button type="button" class="btn btn-outline btn-sm" onclick="loadRecipes(true)">Retry</button>
          </div>
        `;
      }
    }
  }
}

function loadMoreRecipes() {
  state.page += 1;
  loadRecipes(false);
}

// ---------------- Recipe Detail & Guided Cooking Timer ----------------
let recipeModalRequestId = 0;
let recipeModalAbortController = null;

function animateCardToDetailHero(triggerEl) {
  const detailHero = document.querySelector("#recipeModal .detail-hero");
  if (!detailHero || prefersReducedMotion()) return;

  const sourceCard = triggerEl && triggerEl.closest ? triggerEl.closest(".recipe-card") : null;
  const sourceImg = sourceCard ? sourceCard.querySelector(".card-img") : null;
  if (!sourceImg) {
    detailHero.classList.add("is-curtain-revealing");
    return;
  }

  const srcRect = sourceImg.getBoundingClientRect();
  const dstRect = detailHero.getBoundingClientRect();
  const isVisible =
    srcRect.width > 0 &&
    srcRect.height > 0 &&
    srcRect.bottom > 0 &&
    srcRect.top < window.innerHeight &&
    dstRect.width > 0 &&
    dstRect.height > 0;

  if (!isVisible) {
    detailHero.classList.add("is-curtain-revealing");
    return;
  }

  const dx = srcRect.left + srcRect.width / 2 - (dstRect.left + dstRect.width / 2);
  const dy = srcRect.top + srcRect.height / 2 - (dstRect.top + dstRect.height / 2);
  const sx = srcRect.width / dstRect.width;
  const sy = srcRect.height / dstRect.height;

  detailHero.style.transformOrigin = "center center";
  detailHero.animate(
    [
      { transform: `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})` },
      { transform: "translate(0, 0) scale(1, 1)" },
    ],
    {
      duration: 280,
      easing: "cubic-bezier(0.22, 1, 0.36, 1)",
      fill: "none",
    }
  );
}

async function openRecipeModal(recipeId, triggerEl = null) {
  const reqId = ++recipeModalRequestId;
  if (recipeModalAbortController) recipeModalAbortController.abort();
  recipeModalAbortController = new AbortController();

  try {
    const res = await fetch(`/api/recipes/${recipeId}`, {
      signal: recipeModalAbortController.signal,
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const recipeData = await res.json();
    if (reqId !== recipeModalRequestId) return;

    activeRecipe = recipeData;
    stopAllTimers();
    cookingSession = null;

    if (activeRecipe && activeRecipe.id >= 0) {
      SousChefRecommender.recordInteraction(SousChefRecommender.getUserId(), activeRecipe.id, "view");
    }

    renderRecipeOverview();
    openModal("recipeModal", triggerEl);
    requestAnimationFrame(() => animateCardToDetailHero(triggerEl));
  } catch (err) {
    if (err.name === "AbortError" || reqId !== recipeModalRequestId) return;
    showToast("Could not open recipe details");
  }
}

function openDishObject(dish, triggerEl = null) {
  if (!dish) return;
  recipeModalRequestId += 1;
  if (recipeModalAbortController) recipeModalAbortController.abort();
  activeRecipe = dish;
  stopAllTimers();
  cookingSession = null;
  renderRecipeOverview();
  openModal("recipeModal", triggerEl);
  requestAnimationFrame(() => animateCardToDetailHero(triggerEl));
}

function closeRecipeModal() {
  recipeModalRequestId += 1;
  if (recipeModalAbortController) recipeModalAbortController.abort();
  inlineSwapToken += 1;
  inlineSimplifyToken += 1;
  stopAllTimers();
  cookingSession = null;
  closeModal("recipeModal");
}

function renderRecipeOverview() {
  const r = activeRecipe;
  const body = document.getElementById("recipeModalBody");
  const timeLabel = `${r.time_estimated ? "~" : ""}${r.cooking_time} min`;
  const saved = isDishSaved(r);
  const cuisineLabel = (r.cuisines && r.cuisines[0]) || "Global";
  const similar = r.id >= 0 ? SousChefRecommender.getSimilarRecipes(r.id, 6) : [];
  const reaction = r.id >= 0 ? SousChefRecommender.getRecipeReaction(SousChefRecommender.getUserId(), r.id) : null;
  const isLiked = reaction === "like";
  const isDisliked = reaction === "not_interested";

  const calSummary =
    typeof r.total_calories === "number"
      ? `${r.total_calories.toLocaleString()} kcal total (${(r.per_serving_calories || 0).toLocaleString()} kcal / serving)`
      : null;
  const metaItems = [...(r.cuisines || []).slice(0, 2), r.skill_level || "Easy", timeLabel, calSummary].filter(Boolean);
  const stepsList = Array.isArray(r.steps) ? r.steps : [];

  body.innerHTML = `
    <div class="detail-header-spread">
      <div class="detail-hero">
        <img src="${r.image_url}" alt="${escapeHtml(r.title)}, ${escapeHtml(cuisineLabel)} dish" onerror="this.src='${PLACEHOLDER_SVG}'" />
      </div>
      <div class="detail-header-copy">
        <div class="detail-meta-line">${metaItems.map((m) => `<span>${escapeHtml(m)}</span>`).join('<span aria-hidden="true">·</span>')}</div>
        <h2 id="recipeModalTitle" class="detail-title">${escapeHtml(r.title)}</h2>
        <p class="detail-desc">${escapeHtml(r.description || "")}</p>
        <div class="detail-primary-actions">
          <button type="button" class="btn btn-primary btn-lg" onclick="startCookingMode()">
            ${ICONS.play} Start Cooking
          </button>
          <button type="button" class="btn btn-outline ${saved ? "saved" : ""}" id="detailSaveBtn" aria-pressed="${saved}" onclick="toggleSaveDish(activeRecipe, this)">
            ${renderSaveIconLayers(saved)} <span>${saved ? "Saved" : "Save"}</span>
          </button>
        </div>
        ${
          r.id >= 0
            ? `
          <div class="detail-feedback-row" role="group" aria-label="Recipe feedback">
            <button type="button" id="detailLikeBtn" class="btn ${isLiked ? "btn-primary" : "btn-outline"} btn-sm" aria-pressed="${isLiked}" onclick="recordDetailFeedback('like', this)">
              ${ICONS.thumbUp} Like
            </button>
            <button type="button" class="btn btn-outline btn-sm" onclick="recordDetailFeedback('cooked', this)">
              ${ICONS.check} Mark as Cooked
            </button>
            <button type="button" id="detailDislikeBtn" class="btn ${isDisliked ? "btn-primary" : "btn-outline"} btn-sm" aria-pressed="${isDisliked}" onclick="recordDetailFeedback('not_interested', this)">
              ${ICONS.thumbDown} Dislike
            </button>
            <button type="button" class="btn btn-outline btn-sm btn-mascot" onclick="openAIChefWithPrompt('Tell me tips for ${escapeHtml(r.title)}')">
              <img src="/static/img/souschef-mascot.jpg" alt="" class="mascot-avatar-btn" aria-hidden="true" />
              Ask SousChef AI
            </button>
          </div>`
            : ""
        }
      </div>
    </div>

    <div class="detail-mobile-jump">
      <button type="button" class="btn btn-outline btn-sm" onclick="document.getElementById('detailIngredientsSection')?.scrollIntoView({behavior: prefersReducedMotion() ? 'auto' : 'smooth'})">Ingredients</button>
      <button type="button" class="btn btn-outline btn-sm" onclick="document.getElementById('detailMethodSection')?.scrollIntoView({behavior: prefersReducedMotion() ? 'auto' : 'smooth'})">Method</button>
    </div>

    <div class="detail-cookbook-spread">
      <section class="ingredients-box" id="detailIngredientsSection" aria-labelledby="ingredientsHeading">
        <div class="ing-header-row">
          <div>
            <h3 id="ingredientsHeading">Ingredients</h3>
            <span class="ing-ready-count" id="ingReadyCount">0 / ${r.ingredients.filter((i) => i && i.trim()).length} Have</span>
          </div>
          <button type="button" class="btn btn-outline btn-sm" id="markAllIngBtn" onclick="toggleAllIngredients()">Mark All Have</button>
        </div>
        <ul class="ing-list">
          ${r.ingredients
            .map((ing, idx) => {
              if (!ing || !ing.trim()) return "";
              const calItem = Array.isArray(r.ingredient_calories) ? r.ingredient_calories[idx] : null;
              const calText = calItem
                ? `${calItem.calories.toLocaleString()} kcal${calItem.grams > 0 ? ` · ${Math.round(calItem.grams)}g` : ""}`
                : "";
              const matchedTitle = calItem
                ? `USDA match: ${calItem.matched_food}${calItem.note ? ` (${calItem.note})` : ""}`
                : "Ask SousChef AI to replace this ingredient";
              return `
            <li class="ing-item" onclick="toggleIngredientCheck(this)">
              <div class="ing-item-top">
                <div class="ing-item-left">
                  <input type="checkbox" aria-label="${escapeHtml(ing)}" onclick="event.stopPropagation(); syncIngredientRow(this.closest('.ing-item'), this.checked)" />
                  <span>${escapeHtml(ing)}</span>
                </div>
                <button type="button" class="ing-swap-btn" onclick="event.stopPropagation(); replaceIngredientWithAI(${idx}, this)" title="Ask SousChef AI to replace this ingredient">
                  AI Swap
                </button>
              </div>
              <div class="ing-sub-row">
                ${
                  calText
                    ? `<span tabindex="0" title="${escapeHtml(matchedTitle)}" aria-label="${escapeHtml(calText)} (${escapeHtml(matchedTitle)})">${escapeHtml(calText)}</span>`
                    : `<span></span>`
                }
                <span class="ing-status-text">Need</span>
              </div>
              <div class="inline-ai-slot" id="inlineSwapSlot-${idx}" onclick="event.stopPropagation()"></div>
            </li>`;
            })
            .join("")}
        </ul>
        ${
          typeof r.total_calories === "number"
            ? `<div class="ing-total-footer">
                 <span>Total: <strong>${r.total_calories.toLocaleString()} kcal</strong></span>
                 <span>Per Serving (${r.servings_num || 4}): <strong>${(r.per_serving_calories || 0).toLocaleString()} kcal</strong></span>
               </div>`
            : ""
        }
      </section>

      <section class="method-box" id="detailMethodSection" aria-labelledby="methodHeading">
        <h3 id="methodHeading">Method</h3>
        <ol class="method-list">
          ${stepsList
            .map(
              (st) => `
            <li class="method-step-item">
              <span class="method-step-num">${st.step_number}.</span>
              <div>
                <p class="method-step-text">${escapeHtml(st.text)}</p>
                ${
                  st.duration_seconds > 0
                    ? `<div class="method-step-time">${formatDurationHuman(st.duration_seconds)}</div>`
                    : ""
                }
              </div>
            </li>`
            )
            .join("")}
        </ol>
      </section>
    </div>

    <div class="detail-body">

      <div class="detail-comments-section" id="recipeCommentsSection">
        <div class="comments-header">
          <h3>Comments <span class="comments-count-badge" id="commentsCountBadge">0</span></h3>
          <p class="section-sub" style="font-size: 0.85rem;">Share a cooking tip, review, or variation for this dish</p>
        </div>
        <form class="comment-form" id="commentForm" onsubmit="submitRecipeComment(event)">
          <div class="comment-form-row">
            <label for="commentAuthor" class="sr-only">Your name (optional)</label>
            <input
              type="text"
              id="commentAuthor"
              class="comment-input"
              maxlength="60"
              placeholder="Your name (optional)"
            />
          </div>
          <div class="comment-form-row">
            <label for="commentText" class="sr-only">Write a comment</label>
            <textarea
              id="commentText"
              class="comment-textarea"
              rows="3"
              maxlength="500"
              required
              placeholder="Share your thoughts, tips, or tweaks for this dish..."
            ></textarea>
          </div>
          <div class="comment-form-actions">
            <button type="submit" class="btn btn-primary btn-sm" id="postCommentBtn">Post Comment</button>
          </div>
        </form>
        <div class="comment-list" id="commentsList" aria-live="polite">
          <p class="comments-empty">Loading comments...</p>
        </div>
      </div>

      ${
        similar.length
          ? `<div class="detail-more-like-this">
               <h3 style="margin-bottom: 12px;">More Like This</h3>
               <div class="carousel-track" id="moreLikeThisTrack"></div>
             </div>`
          : ""
      }
    </div>
  `;

  loadRecipeComments(r.id);

  const moreTrack = document.getElementById("moreLikeThisTrack");
  if (moreTrack && similar.length) {
    similar.forEach((sim) => {
      moreTrack.appendChild(renderRecipeCard(sim, true, false));
    });
  }
}

function recordDetailFeedback(type, btnEl) {
  if (!activeRecipe || activeRecipe.id < 0) return;
  const uid = SousChefRecommender.getUserId();

  if (type === "cooked") {
    SousChefRecommender.recordInteraction(uid, activeRecipe.id, "cooked");
    if (btnEl) {
      btnEl.classList.add("btn-primary");
      btnEl.classList.remove("btn-outline");
    }
    const history = getHistory();
    if (!history.some((h) => h.id === activeRecipe.id)) {
      history.unshift({
        id: activeRecipe.id,
        title: activeRecipe.title,
        cuisine: (activeRecipe.cuisines && activeRecipe.cuisines[0]) || "Global",
        image_url: activeRecipe.image_url,
        duration_seconds: (activeRecipe.cooking_time || 20) * 60,
        estimated_minutes: activeRecipe.cooking_time,
        completed_at: new Date().toISOString(),
      });
      saveHistory(history);
    }
    showToast(`Marked "${activeRecipe.title}" as cooked`, {
      badge: "cooked",
      title: "Dish Completed!",
    });
  } else if (type === "like" || type === "not_interested") {
    const next = SousChefRecommender.toggleReaction(uid, activeRecipe.id, type);
    const likeBtn = document.getElementById("detailLikeBtn");
    const dislikeBtn = document.getElementById("detailDislikeBtn");
    const isLiked = next === "like";
    const isDisliked = next === "not_interested";

    if (likeBtn) {
      likeBtn.classList.toggle("btn-primary", isLiked);
      likeBtn.classList.toggle("btn-outline", !isLiked);
      likeBtn.setAttribute("aria-pressed", String(isLiked));
    }
    if (dislikeBtn) {
      dislikeBtn.classList.toggle("btn-primary", isDisliked);
      dislikeBtn.classList.toggle("btn-outline", !isDisliked);
      dislikeBtn.setAttribute("aria-pressed", String(isDisliked));
    }
    syncCardReactionButtons(activeRecipe.id);

    if (type === "like") {
      showToast(
        isLiked
          ? `More dishes like "${activeRecipe.title}" will appear in your feed`
          : `Removed like for "${activeRecipe.title}"`,
        {
          badge: "like",
          title: isLiked ? "Taste Profile Updated" : "Like Removed",
        }
      );
    } else {
      showToast(
        isDisliked
          ? `We'll show fewer dishes like "${activeRecipe.title}"`
          : `Removed dislike for "${activeRecipe.title}"`,
        {
          badge: "dislike",
          title: isDisliked ? "Feed Adjusted" : "Dislike Removed",
        }
      );
      if (isDisliked) closeRecipeModal();
    }
  }
  if (type === "cooked") {
    refreshDiscoveryExperience({ reason: "interaction" });
  }
}

function getLocalCommentsMap() {
  try {
    return JSON.parse(localStorage.getItem(COMMENTS_KEY) || "{}");
  } catch {
    return {};
  }
}

function formatCommentDate(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  } catch {
    return "";
  }
}

function renderRecipeComments(comments) {
  const listEl = document.getElementById("commentsList");
  const badgeEl = document.getElementById("commentsCountBadge");
  if (!listEl) return;
  if (badgeEl) badgeEl.textContent = String(comments.length);

  if (!comments.length) {
    listEl.innerHTML = `<p class="comments-empty">No comments yet. Be the first to share your thoughts!</p>`;
    return;
  }

  listEl.innerHTML = comments
    .map(
      (c) => `
      <article class="comment-item">
        <div class="comment-meta">
          <strong class="comment-author">${escapeHtml(c.author || "Home Cook")}</strong>
          <span class="comment-date">${escapeHtml(formatCommentDate(c.created_at))}</span>
        </div>
        <p class="comment-text">${escapeHtml(c.text || "")}</p>
      </article>
    `
    )
    .join("");
}

async function loadRecipeComments(recipeId) {
  if (recipeId < 0) {
    const map = getLocalCommentsMap();
    renderRecipeComments(map[String(recipeId)] || []);
    return;
  }
  try {
    const res = await fetch(`/api/recipes/${recipeId}/comments`);
    if (!res.ok) throw new Error("Failed to load comments");
    const data = await res.json();
    renderRecipeComments(data.comments || []);
  } catch {
    renderRecipeComments([]);
  }
}

async function submitRecipeComment(e) {
  e.preventDefault();
  if (!activeRecipe) return;

  const authorInput = document.getElementById("commentAuthor");
  const textInput = document.getElementById("commentText");
  const submitBtn = document.getElementById("postCommentBtn");
  const text = (textInput?.value || "").trim();
  const author = (authorInput?.value || "").trim() || "Home Cook";

  if (!text) return;

  if (activeRecipe.id < 0) {
    const map = getLocalCommentsMap();
    const key = String(activeRecipe.id);
    const list = map[key] || [];
    list.unshift({
      id: Date.now().toString(36),
      author,
      text,
      created_at: new Date().toISOString(),
    });
    map[key] = list;
    localStorage.setItem(COMMENTS_KEY, JSON.stringify(map));
    if (textInput) textInput.value = "";
    renderRecipeComments(list);
    showToast("Comment posted");
    return;
  }

  if (submitBtn) submitBtn.disabled = true;
  try {
    const res = await fetch(`/api/recipes/${activeRecipe.id}/comments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ author, text }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Could not post comment");
    if (textInput) textInput.value = "";
    renderRecipeComments(data.comments || []);
    showToast("Comment posted");
  } catch (err) {
    showToast(err.message || "Could not post comment");
  } finally {
    if (submitBtn) submitBtn.disabled = false;
  }
}

function toggleIngredientCheck(li) {
  const cb = li.querySelector("input");
  cb.checked = !cb.checked;
  syncIngredientRow(li, cb.checked);
}

function toggleAllIngredients() {
  const allRows = Array.from(document.querySelectorAll("#recipeModalBody .ing-item"));
  if (!allRows.length) return;
  const allChecked = allRows.every((row) => row.classList.contains("checked"));
  const targetState = !allChecked;
  allRows.forEach((row) => {
    const cb = row.querySelector("input");
    if (cb) cb.checked = targetState;
    syncIngredientRow(row, targetState);
  });
}

function syncIngredientRow(li, isChecked) {
  li.classList.toggle("checked", isChecked);
  const pill = li.querySelector(".ing-status-text");
  if (pill) pill.textContent = isChecked ? "Have it" : "Need";
  const allRows = document.querySelectorAll("#recipeModalBody .ing-item");
  const checkedCount = document.querySelectorAll("#recipeModalBody .ing-item.checked").length;
  const counter = document.getElementById("ingReadyCount");
  if (counter) {
    counter.textContent = `${checkedCount} / ${allRows.length} Have`;
    counter.classList.toggle("all-ready", allRows.length > 0 && checkedCount === allRows.length);
  }
  const markAllBtn = document.getElementById("markAllIngBtn");
  if (markAllBtn) {
    markAllBtn.textContent = allRows.length > 0 && checkedCount === allRows.length ? "Unmark All" : "Mark All Have";
  }
}

// ---------------- Active Cooking Timer Mode ----------------
function startCookingMode() {
  const r = activeRecipe;
  cookingSession = {
    elapsedSeconds: 0,
    targetSeconds: (r.cooking_time || 20) * 60,
    currentStepIdx: 0,
    completedSteps: new Set(),
    stepRemaining: r.steps[0].duration_seconds || 0,
    stepRunning: (r.steps[0].duration_seconds || 0) > 0,
  };

  renderActiveCookingStep();
  startOverallTimer();
  if (cookingSession.stepRunning) startStepTimer();
}

function startOverallTimer() {
  clearInterval(overallTimerInterval);
  overallTimerInterval = setInterval(() => {
    if (!cookingSession) return;
    cookingSession.elapsedSeconds += 1;
    const clockEl = document.getElementById("overallElapsedClock");
    const progEl = document.getElementById("overallProgressFill");
    if (clockEl) clockEl.textContent = formatClock(cookingSession.elapsedSeconds);
    if (progEl) {
      const pct = Math.min(100, Math.round((cookingSession.elapsedSeconds / cookingSession.targetSeconds) * 100));
      progEl.style.width = `${pct}%`;
    }
  }, 1000);
}

function startStepTimer() {
  clearInterval(stepTimerInterval);
  stepTimerInterval = setInterval(() => {
    if (!cookingSession || !cookingSession.stepRunning) return;
    if (cookingSession.stepRemaining > 0) {
      cookingSession.stepRemaining -= 1;
      const el = document.getElementById("stepCountdownClock");
      if (el) el.textContent = formatClock(cookingSession.stepRemaining);
      if (cookingSession.stepRemaining === 0) {
        cookingSession.stepRunning = false;
        clearInterval(stepTimerInterval);
        playGentleChime();
        const statusEl = document.getElementById("stepTimerStatus");
        if (statusEl) statusEl.textContent = "Step timer complete. Ready for next step.";
      }
    }
  }, 1000);
}

function toggleStepTimerPause() {
  if (!cookingSession) return;
  cookingSession.stepRunning = !cookingSession.stepRunning;
  if (cookingSession.stepRunning) startStepTimer();
  else clearInterval(stepTimerInterval);
  const btn = document.getElementById("stepPauseBtn");
  if (btn) btn.innerHTML = cookingSession.stepRunning ? `${ICONS.pause} Pause` : `${ICONS.play} Resume`;
}

function resetStepTimer() {
  if (!cookingSession) return;
  const step = activeRecipe.steps[cookingSession.currentStepIdx];
  cookingSession.stepRemaining = step.duration_seconds || 0;
  cookingSession.stepRunning = false;
  clearInterval(stepTimerInterval);
  const el = document.getElementById("stepCountdownClock");
  if (el) el.textContent = formatClock(cookingSession.stepRemaining);
  const btn = document.getElementById("stepPauseBtn");
  if (btn) btn.innerHTML = `${ICONS.play} Start`;
}

function stopAllTimers() {
  clearInterval(overallTimerInterval);
  clearInterval(stepTimerInterval);
}

function renderActiveCookingStep() {
  const r = activeRecipe;
  const sIdx = cookingSession.currentStepIdx;
  const step = r.steps[sIdx];
  const isLast = sIdx === r.steps.length - 1;
  const body = document.getElementById("recipeModalBody");
  const pct = Math.min(100, Math.round((cookingSession.elapsedSeconds / cookingSession.targetSeconds) * 100));

  body.innerHTML = `
    <div class="cooking-mode-panel">
      <div class="timer-topbar">
        <div>
          <div class="timer-label">Recipe Timer</div>
          <div class="timer-clock" id="overallElapsedClock">${formatClock(cookingSession.elapsedSeconds)}</div>
        </div>
        <div style="text-align: right;">
          <div class="timer-label">Estimated</div>
          <div style="font-weight: 700; font-size: 1rem;">${r.cooking_time} min</div>
        </div>
        <div style="width: 100%;">
          <div class="overall-progress-track">
            <div class="overall-progress-fill" id="overallProgressFill" style="width: ${pct}%;"></div>
          </div>
        </div>
      </div>

      <h2 id="recipeModalTitle" style="margin-bottom: 12px;">${escapeHtml(r.title)}</h2>

      <div class="step-dots">
        ${r.steps
          .map((st, idx) => {
            const cls = idx === sIdx ? "current" : cookingSession.completedSteps.has(idx) ? "done" : "";
            return `<button type="button" class="step-dot ${cls}" onclick="jumpToStep(${idx})">Step ${st.step_number}</button>`;
          })
          .join("")}
      </div>

      <div class="step-card-active">
        <div class="step-header">
          <span class="step-pill">Step ${step.step_number} of ${r.steps.length}</span>
          <div style="display:flex; gap:8px; align-items:center;">
            <button type="button" class="btn btn-outline btn-sm btn-mascot" id="simplifyStepBtn" aria-expanded="false" aria-controls="inlineSimplifySlot" onclick="simplifyActiveStep(this)" title="Ask SousChef AI to break down this step">
              <img src="/static/img/souschef-mascot.jpg" alt="" class="mascot-avatar-btn" aria-hidden="true" />
              Simplify Step
            </button>
            <button type="button" class="btn btn-ghost btn-sm" onclick="renderRecipeOverview(); stopAllTimers();">
              Exit Timer
            </button>
          </div>
        </div>

        <p class="step-instruction">${highlightJargon(escapeHtml(step.text))}</p>
        <div id="inlineSimplifySlot" aria-live="polite"></div>

        ${
          step.duration_seconds > 0
            ? `
          <div class="step-timer-box">
            <div>
              <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: var(--amber);">
                Step Timer (${formatDurationHuman(step.duration_seconds)})
              </div>
              <div class="step-countdown" id="stepCountdownClock">${formatClock(cookingSession.stepRemaining)}</div>
              <div id="stepTimerStatus" style="font-size: 0.82rem; color: var(--amber);" aria-live="polite"></div>
            </div>
            <div style="display: flex; gap: 8px;">
              <button type="button" class="btn btn-outline btn-sm" id="stepPauseBtn" onclick="toggleStepTimerPause()">
                ${cookingSession.stepRunning ? `${ICONS.pause} Pause` : `${ICONS.play} Start`}
              </button>
              <button type="button" class="btn btn-ghost btn-sm" onclick="resetStepTimer()">${ICONS.reset} Reset</button>
            </div>
          </div>`
            : ""
        }

        <div class="step-actions">
          <button
            type="button"
            class="btn btn-outline"
            ${sIdx === 0 ? "disabled" : ""}
            onclick="jumpToStep(${sIdx - 1})"
          >
            Previous
          </button>

          ${
            isLast
              ? `<button type="button" class="btn btn-success btn-lg" onclick="finishCookingRecipe()">
                   ${ICONS.check} Finish Recipe
                 </button>`
              : `<button type="button" class="btn btn-primary btn-lg" onclick="completeCurrentStep()">
                   ${ICONS.check} Complete Step &amp; Next
                 </button>`
          }
        </div>
      </div>
    </div>
  `;
  attachJargonListeners();
}

function jumpToStep(idx) {
  if (!cookingSession || idx < 0 || idx >= activeRecipe.steps.length) return;
  clearInterval(stepTimerInterval);
  cookingSession.currentStepIdx = idx;
  const dur = activeRecipe.steps[idx].duration_seconds || 0;
  cookingSession.stepRemaining = dur;
  cookingSession.stepRunning = dur > 0;
  renderActiveCookingStep();
  if (cookingSession.stepRunning) startStepTimer();
}

function completeCurrentStep() {
  if (!cookingSession) return;
  cookingSession.completedSteps.add(cookingSession.currentStepIdx);
  if (cookingSession.currentStepIdx < activeRecipe.steps.length - 1) {
    jumpToStep(cookingSession.currentStepIdx + 1);
  }
}

function finishCookingRecipe() {
  if (!cookingSession || !activeRecipe) return;
  cookingSession.completedSteps.add(cookingSession.currentStepIdx);
  const totalSeconds = cookingSession.elapsedSeconds;
  stopAllTimers();
  playGentleChime();

  if (activeRecipe.id >= 0) {
    SousChefRecommender.recordInteraction(SousChefRecommender.getUserId(), activeRecipe.id, "cooked");
  }

  const history = getHistory();
  history.unshift({
    id: activeRecipe.id,
    title: activeRecipe.title,
    cuisine: (activeRecipe.cuisines && activeRecipe.cuisines[0]) || "Global",
    image_url: activeRecipe.image_url,
    duration_seconds: totalSeconds,
    estimated_minutes: activeRecipe.cooking_time,
    completed_at: new Date().toISOString(),
  });
  saveHistory(history);
  refreshDiscoveryExperience({ reason: "interaction" });

  const body = document.getElementById("recipeModalBody");
  body.innerHTML = `
    <div class="completion-card">
      <div style="margin-bottom: 12px;">${ICONS.checkCircle}</div>
      <h2 id="recipeModalTitle">Dish Completed</h2>
      <p class="section-sub" style="margin-bottom: 20px;">
        You made <strong>${escapeHtml(activeRecipe.title)}</strong> in
        <strong>${formatClock(totalSeconds)}</strong>.
      </p>
      <p style="color: var(--green); font-weight: 600; font-size: 0.92rem; margin-bottom: 22px;">
        Your recommendations have been updated based on this dish.
      </p>
      <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
        <button type="button" class="btn btn-outline btn-lg btn-mascot" onclick="openAIChefModal('chat', this)">
          <img src="/static/img/souschef-mascot.jpg" alt="" class="mascot-avatar-btn" aria-hidden="true" />
          Ask SousChef AI
        </button>
        <button type="button" class="btn btn-primary btn-lg" onclick="closeRecipeModal()">Done</button>
      </div>
    </div>
  `;
}

// ---------------- Jargon Tooltips ----------------
function highlightJargon(escapedText) {
  const terms = Object.keys(JARGON_GLOSSARY).sort((a, b) => b.length - a.length);
  const regex = new RegExp(`\\b(${terms.join("|")})\\b`, "gi");
  return escapedText.replace(regex, (match) => {
    const key = match.toLowerCase();
    return `<span class="jargon-term" tabindex="0" data-term="${key}">${match}</span>`;
  });
}

function attachJargonListeners() {
  const tooltip = document.getElementById("jargonTooltip");
  const showTip = (el) => {
    const def = JARGON_GLOSSARY[el.dataset.term];
    if (!def) return;
    tooltip.textContent = `${el.textContent}: ${def}`;
    tooltip.classList.remove("hidden");
    const rect = el.getBoundingClientRect();
    tooltip.style.left = `${Math.min(window.innerWidth - 290, rect.left)}px`;
    tooltip.style.top = `${rect.bottom + 8}px`;
  };
  const hideTip = () => tooltip.classList.add("hidden");

  document.querySelectorAll(".jargon-term").forEach((el) => {
    el.addEventListener("mouseenter", () => showTip(el));
    el.addEventListener("focus", () => showTip(el));
    el.addEventListener("mouseleave", hideTip);
    el.addEventListener("blur", hideTip);
  });
}

// ---------------- SousChef AI Modal ----------------
let detectedIngredients = [];

function openAIChefModal(initialTab = "chat", triggerEl = null) {
  switchAIChefTab(initialTab);
  openModal("aiChefModal", triggerEl, initialTab === "chat" ? "#aiChefInput" : "#mediaFileInput");
}

function closeAIChefModal() {
  closeModal("aiChefModal");
}

function openAIChefWithPrompt(promptText) {
  openAIChefModal("chat");
  sendQuickPrompt(promptText);
}

let inlineSwapToken = 0;
let inlineSimplifyToken = 0;

function formatAIReplyHtml(text) {
  return escapeHtml(text || "")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br>");
}

async function replaceIngredientWithAI(idx, triggerEl = null) {
  if (!activeRecipe || !activeRecipe.ingredients || !activeRecipe.ingredients[idx]) return;
  const ing = activeRecipe.ingredients[idx];
  const slot = document.getElementById(`inlineSwapSlot-${idx}`);
  if (!slot) return;

  // Toggle collapse if already open and not errored
  if (slot.dataset.open === "true" && !slot.dataset.error) {
    slot.innerHTML = "";
    slot.dataset.open = "false";
    if (triggerEl) triggerEl.setAttribute("aria-expanded", "false");
    return;
  }

  const token = ++inlineSwapToken;
  const recipeSnapshot = activeRecipe;
  slot.dataset.open = "true";
  slot.dataset.error = "";
  if (triggerEl) triggerEl.setAttribute("aria-expanded", "true");

  const busyTimer = setTimeout(() => {
    if (token === inlineSwapToken && activeRecipe === recipeSnapshot) {
      slot.innerHTML = `
        <div class="inline-ai-panel" role="status" aria-busy="true">
          <div class="inline-ai-header">
            <span class="inline-ai-title">Finding pantry swaps for ${escapeHtml(ing)}...</span>
            <button type="button" class="btn btn-ghost btn-sm" onclick="closeInlinePanel('inlineSwapSlot-${idx}', this)">Close</button>
          </div>
        </div>`;
    }
  }, 120);

  try {
    const res = await fetch("/api/ai-chef", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: `Can I replace "${ing}" in ${recipeSnapshot.title}?`,
        mode: "substitute",
        context: {
          recipe_title: recipeSnapshot.title,
          ingredient: ing,
        },
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    clearTimeout(busyTimer);
    if (token !== inlineSwapToken || activeRecipe !== recipeSnapshot) return;

    slot.innerHTML = `
      <div class="inline-ai-panel">
        <div class="inline-ai-header">
          <span class="inline-ai-title">
            <img src="/static/img/souschef-mascot.jpg" alt="" class="mascot-avatar-btn" aria-hidden="true" />
            SousChef AI Swap
          </span>
          <button type="button" class="btn btn-ghost btn-sm" aria-label="Close swap suggestion" onclick="closeInlinePanel('inlineSwapSlot-${idx}', null)">Close</button>
        </div>
        <div>${formatAIReplyHtml(data.reply)}</div>
        <div class="inline-ai-actions">
          <button type="button" class="btn btn-outline btn-sm" onclick="openAIChefWithPrompt('Can I replace ${escapeHtml(ing)} in ${escapeHtml(recipeSnapshot.title)}?')">Ask Follow-up in SousChef AI</button>
        </div>
      </div>`;
  } catch {
    clearTimeout(busyTimer);
    if (token !== inlineSwapToken || activeRecipe !== recipeSnapshot) return;
    slot.dataset.error = "true";
    slot.innerHTML = `
      <div class="inline-ai-panel" role="alert">
        <div class="inline-ai-header">
          <span class="inline-ai-title">Could not load swap suggestion</span>
          <button type="button" class="btn btn-ghost btn-sm" onclick="closeInlinePanel('inlineSwapSlot-${idx}', null)">Close</button>
        </div>
        <div class="inline-ai-actions">
          <button type="button" class="btn btn-outline btn-sm" onclick="replaceIngredientWithAI(${idx})">Retry</button>
        </div>
      </div>`;
  }
}

function closeInlinePanel(slotId, focusTargetId = null) {
  const slot = document.getElementById(slotId);
  if (slot) {
    slot.innerHTML = "";
    slot.dataset.open = "false";
    slot.dataset.error = "";
  }
  if (focusTargetId) {
    const target = document.getElementById(focusTargetId);
    if (target) {
      target.setAttribute("aria-expanded", "false");
      target.focus();
    }
  }
}

function askAISwapFromOverview() {
  if (!activeRecipe) {
    openAIChefModal("chat");
    return;
  }
  openAIChefModal("chat");
  submitAIChefQuery(`Which ingredients in ${activeRecipe.title} can I substitute if I'm missing any?`, {
    mode: "substitute",
    context: {
      recipe_title: activeRecipe.title,
    },
  });
}

async function simplifyActiveStep(triggerEl) {
  if (!activeRecipe || !cookingSession) return;
  const step = activeRecipe.steps[cookingSession.currentStepIdx];
  const slot = document.getElementById("inlineSimplifySlot");
  if (!step || !slot) return;

  if (slot.dataset.open === "true" && !slot.dataset.error) {
    closeInlinePanel("inlineSimplifySlot", "simplifyStepBtn");
    return;
  }

  const token = ++inlineSimplifyToken;
  const recipeSnapshot = activeRecipe;
  const stepIdxSnapshot = cookingSession.currentStepIdx;
  slot.dataset.open = "true";
  slot.dataset.error = "";
  if (triggerEl) triggerEl.setAttribute("aria-expanded", "true");

  const busyTimer = setTimeout(() => {
    if (
      token === inlineSimplifyToken &&
      activeRecipe === recipeSnapshot &&
      cookingSession &&
      cookingSession.currentStepIdx === stepIdxSnapshot
    ) {
      slot.innerHTML = `
        <div class="inline-ai-panel" role="status" aria-busy="true">
          <div class="inline-ai-header">
            <span class="inline-ai-title">Breaking down Step ${step.step_number}...</span>
            <button type="button" class="btn btn-ghost btn-sm" onclick="closeInlinePanel('inlineSimplifySlot', 'simplifyStepBtn')">Close</button>
          </div>
        </div>`;
    }
  }, 120);

  try {
    const res = await fetch("/api/ai-chef", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: `Simplify step ${step.step_number}: ${step.text}`,
        mode: "simplify",
        context: {
          recipe_title: recipeSnapshot.title,
          step_number: step.step_number,
          step_text: step.text,
        },
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    clearTimeout(busyTimer);
    if (
      token !== inlineSimplifyToken ||
      activeRecipe !== recipeSnapshot ||
      !cookingSession ||
      cookingSession.currentStepIdx !== stepIdxSnapshot
    ) {
      return;
    }

    slot.innerHTML = `
      <div class="inline-ai-panel" style="margin-bottom: var(--space-4);">
        <div class="inline-ai-header">
          <span class="inline-ai-title">
            <img src="/static/img/souschef-mascot.jpg" alt="" class="mascot-avatar-btn" aria-hidden="true" />
            Step ${step.step_number} Breakdown
          </span>
          <button type="button" class="btn btn-ghost btn-sm" aria-label="Collapse simplified step" onclick="closeInlinePanel('inlineSimplifySlot', 'simplifyStepBtn')">Collapse</button>
        </div>
        <div>${formatAIReplyHtml(data.reply)}</div>
      </div>`;
  } catch {
    clearTimeout(busyTimer);
    if (token !== inlineSimplifyToken || activeRecipe !== recipeSnapshot) return;
    slot.dataset.error = "true";
    slot.innerHTML = `
      <div class="inline-ai-panel" role="alert" style="margin-bottom: var(--space-4);">
        <div class="inline-ai-header">
          <span class="inline-ai-title">Could not simplify this step</span>
          <button type="button" class="btn btn-ghost btn-sm" onclick="closeInlinePanel('inlineSimplifySlot', 'simplifyStepBtn')">Close</button>
        </div>
        <div class="inline-ai-actions">
          <button type="button" class="btn btn-outline btn-sm" onclick="simplifyActiveStep(document.getElementById('simplifyStepBtn'))">Retry</button>
        </div>
      </div>`;
  }
}

function switchAIChefTab(tab) {
  const isChat = tab === "chat";
  document.getElementById("aiTabChat").classList.toggle("hidden", !isChat);
  document.getElementById("aiTabMedia").classList.toggle("hidden", isChat);
  document.getElementById("aiTabChatBtn").classList.toggle("active", isChat);
  document.getElementById("aiTabChatBtn").setAttribute("aria-selected", String(isChat));
  document.getElementById("aiTabMediaBtn").classList.toggle("active", !isChat);
  document.getElementById("aiTabMediaBtn").setAttribute("aria-selected", String(!isChat));
}

async function handleMediaUpload(e) {
  const file = e.target.files[0];
  if (!file) return;
  const label = document.getElementById("mediaDropLabel");
  label.textContent = `Analyzing "${file.name}"...`;

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch("/api/ai-chef/analyze-media", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    detectedIngredients = (data.ingredients || []).map((ing) =>
      typeof ing === "string" ? { name: ing, portion: "" } : { name: ing.name || "", portion: ing.portion || "" }
    );
    document.getElementById("mediaAnalysisNote").textContent = data.note || "Review your ingredients below:";
    document.getElementById("mediaAnalysisResult").classList.remove("hidden");
    renderDetectedIngredients();
    label.textContent = `Selected: ${file.name} (click to change)`;
  } catch {
    label.textContent = "Upload failed. Click to try another file.";
  }
}

function renderDetectedIngredients() {
  const container = document.getElementById("detectedIngChips");
  if (!detectedIngredients.length) {
    container.innerHTML = `<span class="section-sub">No ingredients listed. Add one below.</span>`;
    return;
  }
  container.innerHTML = detectedIngredients
    .map(
      (item, idx) => `
      <div class="ing-edit-row">
        <input
          type="text"
          class="ing-portion-input"
          aria-label="Portion for ingredient ${idx + 1}"
          placeholder="Portion (e.g. 200g)"
          value="${escapeHtml(item.portion)}"
          oninput="detectedIngredients[${idx}].portion = this.value"
        />
        <input
          type="text"
          class="ing-name-input"
          aria-label="Ingredient ${idx + 1} name"
          placeholder="Ingredient name"
          value="${escapeHtml(item.name)}"
          oninput="detectedIngredients[${idx}].name = this.value"
        />
        <button type="button" class="ing-remove-btn" onclick="removeDetectedIngredient(${idx})" aria-label="Remove ingredient" title="Remove">×</button>
      </div>`
    )
    .join("");
}

function removeDetectedIngredient(idx) {
  detectedIngredients.splice(idx, 1);
  renderDetectedIngredients();
}

function addDetectedIngredient(e) {
  e.preventDefault();
  const portionInput = document.getElementById("newDetectedPortionInput");
  const nameInput = document.getElementById("newDetectedIngInput");
  const portion = portionInput ? portionInput.value.trim() : "";
  const name = nameInput.value.trim().toLowerCase();
  if (name) {
    detectedIngredients.push({ name, portion });
    renderDetectedIngredients();
  }
  if (portionInput) portionInput.value = "";
  nameInput.value = "";
}

let suggestedDishes = [];
let activeSuggestedCuisine = "All";

async function generateCustomDishFromMedia() {
  const valid = detectedIngredients.filter((item) => item.name && item.name.trim());
  if (!valid.length) return;
  const res = await fetch("/api/ai-chef/custom-dish", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ingredients: valid }),
  });
  const data = await res.json();
  suggestedDishes = data.dishes || (data.custom_recipe ? [data.custom_recipe] : []);
  activeSuggestedCuisine = "All";

  const summaryText = valid.map((p) => `${p.portion} ${p.name}`.trim()).join(", ");
  document.getElementById("suggestedDishesSummary").textContent =
    `Based on your ingredients: ${summaryText}`;

  const cuisines = ["All", ...(data.possible_cuisines || [])];
  const row = document.getElementById("possibleCuisinesRow");
  row.innerHTML = cuisines
    .map(
      (c) => `
      <button
        type="button"
        class="chip ${c === "All" ? "active" : ""}"
        onclick="filterSuggestedCuisine('${escapeHtml(c)}', this)"
      >${escapeHtml(c === "All" ? "All Possible Cuisines" : c)}</button>`
    )
    .join("");

  closeAIChefModal();
  document.getElementById("homeView").classList.add("hidden");
  document.getElementById("suggestedDishesView").classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: getA11ySettings().reduceMotion ? "auto" : "smooth" });
  renderCustomDishSuggestions();
}

function closeSuggestedDishesView() {
  document.getElementById("suggestedDishesView").classList.add("hidden");
  document.getElementById("homeView").classList.remove("hidden");
}

function filterSuggestedCuisine(cuisine, btnEl) {
  activeSuggestedCuisine = cuisine;
  document.querySelectorAll("#possibleCuisinesRow .chip").forEach((b) => b.classList.remove("active"));
  if (btnEl) btnEl.classList.add("active");
  renderCustomDishSuggestions();
}

function renderCustomDishSuggestions() {
  const list = document.getElementById("customDishList");
  const filtered =
    activeSuggestedCuisine === "All"
      ? suggestedDishes
      : suggestedDishes.filter((d) => (d.cuisines || []).includes(activeSuggestedCuisine));

  list.innerHTML = "";
  filtered.forEach((d) => {
    const copy = {
      ...d,
      recommend_reason: d.is_custom ? "SousChef AI Custom" : "Database Match",
    };
    list.appendChild(renderRecipeCard(copy, true, false));
  });
}

function sendQuickPrompt(text) {
  document.getElementById("aiChefInput").value = text;
  submitAIChefQuery(text);
}

function handleAIChefSubmit(e) {
  e.preventDefault();
  const input = document.getElementById("aiChefInput");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  submitAIChefQuery(text);
}

async function submitAIChefQuery(text, options = {}) {
  const box = document.getElementById("aiChatBox");
  const userDiv = document.createElement("div");
  userDiv.className = "chat-msg user";
  userDiv.textContent = text;
  box.appendChild(userDiv);

  const res = await fetch("/api/ai-chef", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: text,
      mode: options.mode || "auto",
      context: options.context || null,
    }),
  });
  const data = await res.json();

  const botRow = document.createElement("div");
  botRow.className = "chat-bot-row";
  const avatar = document.createElement("img");
  avatar.src = "/static/img/souschef-mascot.jpg";
  avatar.alt = "";
  avatar.setAttribute("aria-hidden", "true");
  avatar.className = "chat-bot-avatar";

  const botDiv = document.createElement("div");
  botDiv.className = "chat-msg bot";
  botDiv.innerHTML = escapeHtml(data.reply).replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");

  if (data.recipes && data.recipes.length > 0) {
    data.recipes.forEach((r) => {
      const link = document.createElement("button");
      link.type = "button";
      link.className = "mini-recipe-link";
      link.onclick = () => {
        closeAIChefModal();
        openRecipeModal(r.id);
      };
      link.innerHTML = `
        <img src="${r.image_url}" alt="${escapeHtml(r.title)}" />
        <div>
          <div style="font-weight: 700; font-size: 0.88rem;">${escapeHtml(r.title)}</div>
          <div style="font-size: 0.8rem; color: var(--text-muted);">
            ${r.cooking_time} min • Matches: ${escapeHtml((r.matched_ingredients || []).join(", "))}
          </div>
        </div>
      `;
      botDiv.appendChild(link);
    });
  }

  botRow.appendChild(avatar);
  botRow.appendChild(botDiv);
  box.appendChild(botRow);
  box.scrollTop = box.scrollHeight;
}

// ---------------- History Modal ----------------
function openHistoryModal(triggerEl) {
  renderHistoryList();
  openModal("historyModal", triggerEl);
}

function closeHistoryModal() {
  closeModal("historyModal");
}

function renderHistoryList() {
  const list = document.getElementById("historyList");
  const history = getHistory();
  if (!history.length) {
    list.innerHTML = `<p class="section-sub" style="padding: 18px 0;">No completed recipes yet. Pick one and press Start Cooking.</p>`;
    return;
  }
  list.innerHTML = history
    .map(
      (h) => `
    <div class="history-item" tabindex="0" role="button" onclick="closeHistoryModal(); openRecipeModal(${h.id});" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();closeHistoryModal();openRecipeModal(${h.id});}">
      <img src="${h.image_url}" alt="${escapeHtml(h.title)}, ${escapeHtml(h.cuisine)} dish" />
      <div style="flex: 1;">
        <div style="font-weight: 700;">${escapeHtml(h.title)}</div>
        <div style="font-size: 0.82rem; color: var(--text-muted);">
          ${escapeHtml(h.cuisine)} • Cooked in ${formatClock(h.duration_seconds)}
        </div>
      </div>
      <span class="tag-badge">Cook Again</span>
    </div>`
    )
    .join("");
}

// ---------------- Helpers ----------------
function formatClock(totalSeconds) {
  const hrs = Math.floor(totalSeconds / 3600);
  const mins = Math.floor((totalSeconds % 3600) / 60);
  const secs = totalSeconds % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return hrs > 0 ? `${hrs}:${pad(mins)}:${pad(secs)}` : `${pad(mins)}:${pad(secs)}`;
}

function formatDurationHuman(seconds) {
  if (seconds < 60) return `${seconds} sec`;
  const mins = Math.round(seconds / 60);
  return `${mins} min`;
}

function playGentleChime() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(587.33, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.25);
    gain.gain.setValueAtTime(0.15, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.6);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.6);
  } catch {
    // Ignore audio errors
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
