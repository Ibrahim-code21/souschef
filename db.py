"""
SQLite persistence layer for SousChef (zero external dependencies).

Stores recipe comments, user likes/dislikes, star ratings, personal cooking notes,
custom cookbook collections, saved dishes, weekly meal plans, and aisle-grouped
shopping lists in `data/souschef.db` (or a caller-supplied path for tests).
"""

from __future__ import annotations

from contextlib import contextmanager
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "souschef.db"
LEGACY_COMMENTS_FILE = Path(__file__).resolve().parent / "data" / "comments.json"

DEFAULT_COLLECTIONS = ["Weeknight Dinners", "High Protein", "Desserts"]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SousChefDB:
    """Thread-safe SQLite wrapper using short-lived WAL connections."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=10, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS comments (
                    id TEXT PRIMARY KEY,
                    recipe_id INTEGER NOT NULL,
                    author TEXT NOT NULL,
                    text TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_comments_recipe ON comments(recipe_id, created_at);

                CREATE TABLE IF NOT EXISTS reactions (
                    user_id TEXT NOT NULL,
                    recipe_id INTEGER NOT NULL,
                    reaction TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, recipe_id)
                );

                CREATE TABLE IF NOT EXISTS ratings (
                    user_id TEXT NOT NULL,
                    recipe_id INTEGER NOT NULL,
                    stars INTEGER NOT NULL CHECK(stars >= 1 AND stars <= 5),
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, recipe_id)
                );

                CREATE TABLE IF NOT EXISTS collections (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_collections_user ON collections(user_id);

                CREATE TABLE IF NOT EXISTS saved_items (
                    user_id TEXT NOT NULL,
                    recipe_key TEXT NOT NULL,
                    recipe_id INTEGER,
                    collection_id TEXT,
                    recipe_json TEXT NOT NULL,
                    saved_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, recipe_key)
                );
                CREATE INDEX IF NOT EXISTS idx_saved_user ON saved_items(user_id);

                CREATE TABLE IF NOT EXISTS notes (
                    user_id TEXT NOT NULL,
                    recipe_id INTEGER NOT NULL,
                    note_text TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, recipe_id)
                );

                CREATE TABLE IF NOT EXISTS meal_plans (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    days INTEGER NOT NULL,
                    target_calories INTEGER NOT NULL,
                    dietary TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_meal_plans_user ON meal_plans(user_id, created_at);

                CREATE TABLE IF NOT EXISTS shopping_list (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    item_text TEXT NOT NULL,
                    aisle TEXT NOT NULL,
                    checked INTEGER NOT NULL DEFAULT 0,
                    recipe_title TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_shopping_user ON shopping_list(user_id);
                """
            )
            self._migrate_legacy_comments(conn)

    def _migrate_legacy_comments(self, conn: sqlite3.Connection) -> None:
        if self.db_path != DEFAULT_DB_PATH or not LEGACY_COMMENTS_FILE.exists():
            return
        try:
            with open(LEGACY_COMMENTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return
            for rid_str, items in data.items():
                try:
                    rid = int(rid_str)
                except ValueError:
                    continue
                if not isinstance(items, list):
                    continue
                for c in items:
                    cid = str(c.get("id") or uuid.uuid4().hex[:12])
                    author = str(c.get("author") or "Home Cook")[:60]
                    text = str(c.get("text") or "").strip()[:500]
                    created_at = str(c.get("created_at") or _utc_now())
                    if text:
                        conn.execute(
                            "INSERT OR IGNORE INTO comments (id, recipe_id, author, text, created_at) VALUES (?, ?, ?, ?, ?)",
                            (cid, rid, author, text, created_at),
                        )
        except (OSError, json.JSONDecodeError):
            pass

    # ---------------- Comments ----------------
    def get_comments(self, recipe_id: int) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, author, text, created_at FROM comments WHERE recipe_id = ? ORDER BY created_at DESC",
                (recipe_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def add_comment(self, recipe_id: int, author: str, text: str) -> dict[str, Any]:
        comment = {
            "id": uuid.uuid4().hex[:12],
            "author": (author or "").strip()[:60] or "Home Cook",
            "text": text.strip()[:500],
            "created_at": _utc_now(),
        }
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO comments (id, recipe_id, author, text, created_at) VALUES (?, ?, ?, ?, ?)",
                (comment["id"], recipe_id, comment["author"], comment["text"], comment["created_at"]),
            )
        return comment

    # ---------------- Reactions (Like / Dislike) ----------------
    def set_reaction(self, user_id: str, recipe_id: int, reaction: str | None) -> str | None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            if not reaction:
                conn.execute(
                    "DELETE FROM reactions WHERE user_id = ? AND recipe_id = ?",
                    (uid, recipe_id),
                )
                return None
            conn.execute(
                """
                INSERT INTO reactions (user_id, recipe_id, reaction, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, recipe_id) DO UPDATE SET
                    reaction = excluded.reaction,
                    updated_at = excluded.updated_at
                """,
                (uid, recipe_id, reaction, _utc_now()),
            )
        return reaction

    def get_user_reactions(self, user_id: str) -> dict[int, str]:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT recipe_id, reaction FROM reactions WHERE user_id = ?",
                (uid,),
            ).fetchall()
        return {int(r["recipe_id"]): r["reaction"] for r in rows}

    def get_recipe_reaction_counts(self) -> dict[int, dict[str, int]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT recipe_id, reaction, COUNT(*) AS cnt FROM reactions GROUP BY recipe_id, reaction"
            ).fetchall()
        counts: dict[int, dict[str, int]] = {}
        for r in rows:
            rid = int(r["recipe_id"])
            entry = counts.setdefault(rid, {"likes": 0, "dislikes": 0})
            if r["reaction"] == "like":
                entry["likes"] = int(r["cnt"])
            elif r["reaction"] == "not_interested":
                entry["dislikes"] = int(r["cnt"])
        return counts

    # ---------------- Star Ratings ----------------
    def set_rating(self, user_id: str, recipe_id: int, stars: int) -> dict[str, Any]:
        uid = (user_id or "default").strip() or "default"
        clamped = max(1, min(5, int(stars)))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ratings (user_id, recipe_id, stars, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, recipe_id) DO UPDATE SET
                    stars = excluded.stars,
                    updated_at = excluded.updated_at
                """,
                (uid, recipe_id, clamped, _utc_now()),
            )
        return self.get_recipe_rating_stats(recipe_id, uid)

    def get_user_rating(self, user_id: str, recipe_id: int) -> int | None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            row = conn.execute(
                "SELECT stars FROM ratings WHERE user_id = ? AND recipe_id = ?",
                (uid, recipe_id),
            ).fetchone()
        return int(row["stars"]) if row else None

    def get_recipe_rating_stats(self, recipe_id: int, user_id: str | None = None) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt, AVG(stars) AS avg_stars FROM ratings WHERE recipe_id = ?",
                (recipe_id,),
            ).fetchone()
        cnt = int(row["cnt"] or 0) if row else 0
        avg = round(float(row["avg_stars"]), 2) if row and row["avg_stars"] is not None else 0.0
        result: dict[str, Any] = {"average": avg, "count": cnt}
        if user_id:
            result["user_stars"] = self.get_user_rating(user_id, recipe_id)
        return result

    def get_all_rating_stats(self) -> dict[int, dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT recipe_id, COUNT(*) AS cnt, AVG(stars) AS avg_stars FROM ratings GROUP BY recipe_id"
            ).fetchall()
        return {
            int(r["recipe_id"]): {
                "count": int(r["cnt"]),
                "average": round(float(r["avg_stars"]), 2),
            }
            for r in rows
        }

    # ---------------- Personal Cooking Notes ----------------
    def get_note(self, user_id: str, recipe_id: int) -> dict[str, Any]:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            row = conn.execute(
                "SELECT note_text, updated_at FROM notes WHERE user_id = ? AND recipe_id = ?",
                (uid, recipe_id),
            ).fetchone()
        if not row:
            return {"note_text": "", "updated_at": None}
        return {"note_text": row["note_text"], "updated_at": row["updated_at"]}

    def save_note(self, user_id: str, recipe_id: int, note_text: str) -> dict[str, Any]:
        uid = (user_id or "default").strip() or "default"
        clean = (note_text or "").strip()[:1000]
        now = _utc_now()
        with self._connect() as conn:
            if not clean:
                conn.execute("DELETE FROM notes WHERE user_id = ? AND recipe_id = ?", (uid, recipe_id))
                return {"note_text": "", "updated_at": None}
            conn.execute(
                """
                INSERT INTO notes (user_id, recipe_id, note_text, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, recipe_id) DO UPDATE SET
                    note_text = excluded.note_text,
                    updated_at = excluded.updated_at
                """,
                (uid, recipe_id, clean, now),
            )
        return {"note_text": clean, "updated_at": now}

    # ---------------- Collections & Saved Dishes ----------------
    def _ensure_default_collections(self, conn: sqlite3.Connection, uid: str) -> None:
        existing = conn.execute(
            "SELECT COUNT(*) AS cnt FROM collections WHERE user_id = ?",
            (uid,),
        ).fetchone()
        if existing and int(existing["cnt"]) == 0:
            now = _utc_now()
            for col_name in DEFAULT_COLLECTIONS:
                conn.execute(
                    "INSERT INTO collections (id, user_id, name, created_at) VALUES (?, ?, ?, ?)",
                    (uuid.uuid4().hex[:10], uid, col_name, now),
                )

    def get_collections(self, user_id: str) -> list[dict[str, Any]]:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            self._ensure_default_collections(conn, uid)
            rows = conn.execute(
                "SELECT id, name, created_at FROM collections WHERE user_id = ? ORDER BY created_at ASC, name ASC",
                (uid,),
            ).fetchall()
        return [dict(r) for r in rows]

    def create_collection(self, user_id: str, name: str) -> dict[str, Any]:
        uid = (user_id or "default").strip() or "default"
        clean = (name or "").strip()[:50]
        if not clean:
            raise ValueError("Collection name is required")
        with self._connect() as conn:
            self._ensure_default_collections(conn, uid)
            existing = conn.execute(
                "SELECT id, name, created_at FROM collections WHERE user_id = ? AND LOWER(name) = LOWER(?)",
                (uid, clean),
            ).fetchone()
            if existing:
                return dict(existing)
            col = {"id": uuid.uuid4().hex[:10], "name": clean, "created_at": _utc_now()}
            conn.execute(
                "INSERT INTO collections (id, user_id, name, created_at) VALUES (?, ?, ?, ?)",
                (col["id"], uid, col["name"], col["created_at"]),
            )
            return col

    def delete_collection(self, user_id: str, collection_id: str) -> bool:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            conn.execute(
                "UPDATE saved_items SET collection_id = NULL WHERE user_id = ? AND collection_id = ?",
                (uid, collection_id),
            )
            cur = conn.execute(
                "DELETE FROM collections WHERE user_id = ? AND id = ?",
                (uid, collection_id),
            )
        return cur.rowcount > 0

    def get_saved_items(self, user_id: str) -> list[dict[str, Any]]:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT recipe_key, recipe_id, collection_id, recipe_json, saved_at FROM saved_items WHERE user_id = ? ORDER BY saved_at DESC",
                (uid,),
            ).fetchall()
        items = []
        for r in rows:
            try:
                dish = json.loads(r["recipe_json"])
            except json.JSONDecodeError:
                continue
            dish["_save_key"] = r["recipe_key"]
            dish["collection_id"] = r["collection_id"]
            items.append(dish)
        return items

    def upsert_saved_item(
        self,
        user_id: str,
        recipe_key: str,
        recipe_id: int | None,
        collection_id: str | None,
        recipe_dict: dict[str, Any],
    ) -> None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO saved_items (user_id, recipe_key, recipe_id, collection_id, recipe_json, saved_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, recipe_key) DO UPDATE SET
                    collection_id = COALESCE(excluded.collection_id, saved_items.collection_id),
                    recipe_json = excluded.recipe_json,
                    saved_at = excluded.saved_at
                """,
                (uid, recipe_key, recipe_id, collection_id or None, json.dumps(recipe_dict), _utc_now()),
            )

    def move_saved_item(self, user_id: str, recipe_key: str, collection_id: str | None) -> bool:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE saved_items SET collection_id = ? WHERE user_id = ? AND recipe_key = ?",
                (collection_id or None, uid, recipe_key),
            )
        return cur.rowcount > 0

    def remove_saved_item(self, user_id: str, recipe_key: str) -> bool:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM saved_items WHERE user_id = ? AND recipe_key = ?",
                (uid, recipe_key),
            )
        return cur.rowcount > 0

    def clear_saved_items(self, user_id: str) -> None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            conn.execute("DELETE FROM saved_items WHERE user_id = ?", (uid,))

    # ---------------- Meal Plans ----------------
    def save_meal_plan(
        self,
        user_id: str,
        name: str,
        days: int,
        target_calories: int,
        dietary: str,
        plan_dict: dict[str, Any],
    ) -> dict[str, Any]:
        uid = (user_id or "default").strip() or "default"
        plan_id = uuid.uuid4().hex[:12]
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO meal_plans (id, user_id, name, days, target_calories, dietary, plan_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (plan_id, uid, name, days, target_calories, dietary, json.dumps(plan_dict), now),
            )
        return {
            "id": plan_id,
            "name": name,
            "days": days,
            "target_calories": target_calories,
            "dietary": dietary,
            "created_at": now,
            **plan_dict,
        }

    def get_latest_meal_plan(self, user_id: str) -> dict[str, Any] | None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, name, days, target_calories, dietary, plan_json, created_at FROM meal_plans WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
                (uid,),
            ).fetchone()
        if not row:
            return None
        plan_data = json.loads(row["plan_json"])
        return {
            "id": row["id"],
            "name": row["name"],
            "days": row["days"],
            "target_calories": row["target_calories"],
            "dietary": row["dietary"],
            "created_at": row["created_at"],
            **plan_data,
        }

    # ---------------- Shopping List ----------------
    def get_shopping_list(self, user_id: str) -> list[dict[str, Any]]:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, item_text, aisle, checked, recipe_title, created_at FROM shopping_list WHERE user_id = ? ORDER BY aisle ASC, created_at DESC",
                (uid,),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "item_text": r["item_text"],
                "aisle": r["aisle"],
                "checked": bool(r["checked"]),
                "recipe_title": r["recipe_title"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def add_shopping_items(self, user_id: str, items: list[dict[str, str]]) -> list[dict[str, Any]]:
        uid = (user_id or "default").strip() or "default"
        now = _utc_now()
        with self._connect() as conn:
            existing = {
                row["item_text"].strip().lower()
                for row in conn.execute(
                    "SELECT item_text FROM shopping_list WHERE user_id = ?",
                    (uid,),
                ).fetchall()
            }
            for entry in items:
                text = (entry.get("item_text") or "").strip()[:200]
                if not text or text.lower() in existing:
                    continue
                aisle = (entry.get("aisle") or "Pantry & Spices").strip()[:50]
                r_title = (entry.get("recipe_title") or "").strip()[:120]
                conn.execute(
                    "INSERT INTO shopping_list (id, user_id, item_text, aisle, checked, recipe_title, created_at) VALUES (?, ?, ?, ?, 0, ?, ?)",
                    (uuid.uuid4().hex[:12], uid, text, aisle, r_title, now),
                )
                existing.add(text.lower())
        return self.get_shopping_list(uid)

    def toggle_shopping_item(self, user_id: str, item_id: str, checked: bool) -> bool:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE shopping_list SET checked = ? WHERE user_id = ? AND id = ?",
                (1 if checked else 0, uid, item_id),
            )
        return cur.rowcount > 0

    def delete_shopping_item(self, user_id: str, item_id: str) -> bool:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM shopping_list WHERE user_id = ? AND id = ?",
                (uid, item_id),
            )
        return cur.rowcount > 0

    def clear_shopping_list(self, user_id: str, checked_only: bool = False) -> None:
        uid = (user_id or "default").strip() or "default"
        with self._connect() as conn:
            if checked_only:
                conn.execute("DELETE FROM shopping_list WHERE user_id = ? AND checked = 1", (uid,))
            else:
                conn.execute("DELETE FROM shopping_list WHERE user_id = ?", (uid,))
