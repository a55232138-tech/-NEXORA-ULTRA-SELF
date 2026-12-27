"""Persistent, opt-in group giveaways with a verifiable draw commitment."""
from __future__ import annotations

import hashlib
import random
import secrets
import sqlite3
from pathlib import Path


class GiveawayManager:
    """One active giveaway per chat; entrants opt in explicitly with .giveaway join."""

    def __init__(self, db_path: str | Path = "nexora_data.sqlite3"):
        self.db_path = str(db_path)
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS giveaways (
                    chat_id INTEGER PRIMARY KEY,
                    owner_id INTEGER NOT NULL,
                    prize TEXT NOT NULL,
                    seed TEXT NOT NULL,
                    commitment TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    winner_id INTEGER,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS giveaway_entries (
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY(chat_id, user_id),
                    FOREIGN KEY(chat_id) REFERENCES giveaways(chat_id) ON DELETE CASCADE
                )
            """)

    def _connect(self):
        db = sqlite3.connect(self.db_path)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def create(self, chat_id: int, owner_id: int, prize: str) -> str:
        prize = str(prize).strip()
        if not prize or len(prize) > 240:
            raise ValueError("prize must contain 1..240 characters")
        seed = secrets.token_hex(32)
        commitment = hashlib.sha256(seed.encode("ascii")).hexdigest()
        with self._connect() as db:
            current = db.execute(
                "SELECT status FROM giveaways WHERE chat_id=?", (int(chat_id),)
            ).fetchone()
            if current and current[0] == "active":
                raise ValueError("an active giveaway already exists in this chat")
            db.execute("DELETE FROM giveaway_entries WHERE chat_id=?", (int(chat_id),))
            db.execute("""
                INSERT INTO giveaways(chat_id,owner_id,prize,seed,commitment,status,winner_id)
                VALUES(?,?,?,?,?,'active',NULL)
                ON CONFLICT(chat_id) DO UPDATE SET
                    owner_id=excluded.owner_id, prize=excluded.prize,
                    seed=excluded.seed, commitment=excluded.commitment,
                    status='active', winner_id=NULL, created_at=CURRENT_TIMESTAMP
            """, (int(chat_id), int(owner_id), prize, seed, commitment))
        return commitment

    def join(self, chat_id: int, user_id: int) -> bool:
        with self._connect() as db:
            active = db.execute(
                "SELECT 1 FROM giveaways WHERE chat_id=? AND status='active'",
                (int(chat_id),),
            ).fetchone()
            if not active:
                return False
            cur = db.execute(
                "INSERT OR IGNORE INTO giveaway_entries(chat_id,user_id) VALUES(?,?)",
                (int(chat_id), int(user_id)),
            )
            return cur.rowcount == 1

    def status(self, chat_id: int) -> dict | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT owner_id,prize,commitment,status,winner_id FROM giveaways WHERE chat_id=?",
                (int(chat_id),),
            ).fetchone()
            if not row:
                return None
            count = db.execute(
                "SELECT COUNT(*) FROM giveaway_entries WHERE chat_id=?", (int(chat_id),)
            ).fetchone()[0]
        return {
            "owner_id": row[0], "prize": row[1], "commitment": row[2],
            "status": row[3], "winner_id": row[4], "entrants": count,
        }

    def cancel(self, chat_id: int, owner_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute(
                "UPDATE giveaways SET status='cancelled' WHERE chat_id=? AND owner_id=? AND status='active'",
                (int(chat_id), int(owner_id)),
            )
            return cur.rowcount == 1

    def draw(self, chat_id: int, owner_id: int) -> dict:
        with self._connect() as db:
            row = db.execute(
                "SELECT owner_id,prize,seed,commitment,status FROM giveaways WHERE chat_id=?",
                (int(chat_id),),
            ).fetchone()
            if not row or row[4] != "active":
                raise ValueError("there is no active giveaway")
            if int(row[0]) != int(owner_id):
                raise PermissionError("only the giveaway owner can draw")
            entrants = [r[0] for r in db.execute(
                "SELECT user_id FROM giveaway_entries WHERE chat_id=? ORDER BY user_id",
                (int(chat_id),),
            ).fetchall()]
            if not entrants:
                raise ValueError("no one has joined the giveaway")
            seed = row[2]
            commitment = hashlib.sha256(seed.encode("ascii")).hexdigest()
            if commitment != row[3]:
                raise RuntimeError("giveaway seed commitment is invalid")
            index = random.Random(seed).randrange(len(entrants))
            winner = entrants[index]
            db.execute(
                "UPDATE giveaways SET status='drawn',winner_id=? WHERE chat_id=? AND status='active'",
                (winner, int(chat_id)),
            )
        return {
            "winner_id": winner, "prize": row[1], "entrants": entrants,
            "seed": seed, "commitment": commitment, "index": index,
        }
