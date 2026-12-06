# =============================================================================
# cloud/offline_store.py — Local SQLite Offline Transaction Cache
# =============================================================================
# When the internet connection is unavailable, transactions are saved here.
# When connectivity is restored, the main app syncs queued records to Supabase.
# =============================================================================

import sqlite3
import json
import datetime
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import OFFLINE_DB_PATH


class OfflineStore:
    """
    SQLite-based local transaction store.
    Used as a fallback when Supabase is unreachable.
    """

    def __init__(self):
        self.db_path = OFFLINE_DB_PATH
        self._init_db()

    def _init_db(self):
        """Creates the SQLite database and tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pending_transactions (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    data        TEXT NOT NULL,
                    created_at  TEXT NOT NULL,
                    synced      INTEGER DEFAULT 0
                )
            """)
            conn.commit()

    def save_transaction(self, transaction: dict) -> int:
        """
        Saves a transaction to the local SQLite database.
        Returns the row ID of the saved record.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO pending_transactions (data, created_at) VALUES (?, ?)",
                (json.dumps(transaction), datetime.datetime.now().isoformat())
            )
            conn.commit()
            row_id = cursor.lastrowid
            print(f"[OFFLINE] 💾 Transaction saved locally (ID: {row_id}): {transaction.get('reference_no')}")
            return row_id

    def get_unsynced(self) -> list:
        """Returns all transactions that have not yet been synced to Supabase."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT id, data FROM pending_transactions WHERE synced = 0 ORDER BY created_at"
            ).fetchall()
            return [{"local_id": row[0], "transaction": json.loads(row[1])} for row in rows]

    def mark_synced(self, local_id: int):
        """Marks a locally-stored transaction as successfully synced to Supabase."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE pending_transactions SET synced = 1 WHERE id = ?", (local_id,))
            conn.commit()
            print(f"[OFFLINE] ✅ Transaction ID {local_id} marked as synced.")

    def sync_to_cloud(self, cloud_client):
        """
        Attempts to push all unsynced local transactions to Supabase.
        Call this periodically or on reconnection.
        """
        pending = self.get_unsynced()
        if not pending:
            print("[OFFLINE] ✅ No pending offline transactions to sync.")
            return

        print(f"[OFFLINE] 🔄 Syncing {len(pending)} offline transaction(s) to Supabase...")
        for item in pending:
            success = cloud_client.record_transaction(item["transaction"])
            if success:
                self.mark_synced(item["local_id"])

        print("[OFFLINE] ✅ Offline sync complete.")
