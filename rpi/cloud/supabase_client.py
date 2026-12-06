# =============================================================================
# cloud/supabase_client.py — Supabase Cloud Database Client
# =============================================================================
# Handles all cloud operations:
#   - Citizen lookup and balance updates
#   - Transaction recording
#   - Machine heartbeat / status reporting
#   - Offline fallback to SQLite when internet is unavailable
# =============================================================================

import sys
import os
import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SUPABASE_URL, SUPABASE_ANON_KEY, USE_MOCK_HARDWARE


# ─────────────────────────────────────────────
# MOCK CITIZENS DATABASE (used when Supabase is not configured yet)
# ─────────────────────────────────────────────
MOCK_CITIZENS_DB = {
    "QC-2024-001928": {"qcitizen_id": "QC-2024-001928", "name": "Maria Santos",   "balance": 12.50, "contact": "09171234567"},
    "QC-2024-004471": {"qcitizen_id": "QC-2024-004471", "name": "Juan dela Cruz", "balance":  5.00, "contact": "09281234567"},
    "QC-2024-009823": {"qcitizen_id": "QC-2024-009823", "name": "Ana Reyes",      "balance":  0.00, "contact": "09391234567"},
}

MOCK_TRANSACTIONS = []   # In-memory transaction log for mock mode


class SupabaseClient:
    """
    Supabase cloud database client.
    Falls back to an in-memory mock database when:
      - USE_MOCK_HARDWARE = True, OR
      - SUPABASE_URL is not yet configured
    """

    def __init__(self):
        self._is_mock = USE_MOCK_HARDWARE or "your-project-id" in SUPABASE_URL

        if self._is_mock:
            print("[CLOUD] ☁️  Running with MOCK DATABASE (no Supabase connection needed).")
            self._db = dict(MOCK_CITIZENS_DB)  # local copy
        else:
            self._init_supabase()

    def _init_supabase(self):
        """Initializes the real Supabase client."""
        try:
            from supabase import create_client
            self.client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
            print(f"[CLOUD] ✅ Connected to Supabase: {SUPABASE_URL}")
            self._is_mock = False
        except Exception as e:
            print(f"[CLOUD] ❌ Supabase connection failed: {e}. Falling back to offline mode.")
            self._is_mock = True
            self._db = dict(MOCK_CITIZENS_DB)

    # ─────────────────────────────────────────────
    # CITIZEN OPERATIONS
    # ─────────────────────────────────────────────

    def get_citizen(self, qcitizen_id: str) -> dict | None:
        """
        Fetches citizen data by QCitizen ID.
        Returns None if citizen is not found.
        """
        if self._is_mock:
            citizen = self._db.get(qcitizen_id)
            if citizen:
                print(f"[CLOUD] 👤 Mock DB lookup: {qcitizen_id} → Found ({citizen['name']})")
            else:
                print(f"[CLOUD] 👤 Mock DB lookup: {qcitizen_id} → Not found")
            return citizen

        try:
            response = self.client.table("citizens").select("*").eq("qcitizen_id", qcitizen_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            print(f"[CLOUD] ❌ get_citizen error: {e}")
            return self._db.get(qcitizen_id)  # Fallback to cache

    def update_balance(self, qcitizen_id: str, new_balance: float) -> bool:
        """Updates the citizen's balance in the database."""
        if self._is_mock:
            if qcitizen_id in self._db:
                self._db[qcitizen_id]["balance"] = new_balance
                print(f"[CLOUD] 💰 Mock DB updated balance for {qcitizen_id}: PHP {new_balance:.2f}")
            return True

        try:
            self.client.table("citizens").update({"balance": new_balance}).eq("qcitizen_id", qcitizen_id).execute()
            print(f"[CLOUD] ✅ Balance updated in Supabase: {qcitizen_id} → PHP {new_balance:.2f}")
            return True
        except Exception as e:
            print(f"[CLOUD] ❌ update_balance error: {e}")
            return False

    # ─────────────────────────────────────────────
    # TRANSACTION RECORDING
    # ─────────────────────────────────────────────

    def record_transaction(self, data: dict) -> bool:
        """
        Saves a deposit transaction to the database.
        Expected data keys: citizen_id, bottle_category, weight_g,
                           credited_amount, new_balance, reference_no
        """
        transaction = {
            **data,
            "timestamp":  datetime.datetime.now().isoformat(),
            "machine_id": "JVMATA-001",
        }

        if self._is_mock:
            MOCK_TRANSACTIONS.append(transaction)
            print(f"[CLOUD] 📝 Mock transaction recorded: {data['reference_no']} | PHP {data['credited_amount']:.2f}")
            self._print_transaction_log()
            return True

        try:
            self.client.table("transactions").insert(transaction).execute()
            print(f"[CLOUD] ✅ Transaction saved to Supabase: {data['reference_no']}")
            return True
        except Exception as e:
            print(f"[CLOUD] ❌ record_transaction error: {e}")
            # Save to offline SQLite instead
            from cloud.offline_store import OfflineStore
            OfflineStore().save_transaction(transaction)
            return False

    # ─────────────────────────────────────────────
    # MACHINE STATUS REPORTING
    # ─────────────────────────────────────────────

    def update_machine_status(self, fill_level: float, status: str = "ONLINE"):
        """Reports machine fill level and status to the cloud dashboard."""
        if self._is_mock:
            print(f"[CLOUD] 📡 Mock machine heartbeat: Fill={fill_level}% | Status={status}")
            return

        try:
            self.client.table("machines").update({
                "storage_fill_level": fill_level,
                "status":            status,
                "last_ping":         datetime.datetime.now().isoformat(),
            }).eq("id", "JVMATA-001").execute()
        except Exception as e:
            print(f"[CLOUD] ❌ update_machine_status error: {e}")

    # ─────────────────────────────────────────────
    # DEBUG HELPERS
    # ─────────────────────────────────────────────

    def _print_transaction_log(self):
        print(f"\n[CLOUD] 📋 Transaction Log ({len(MOCK_TRANSACTIONS)} total):")
        for t in MOCK_TRANSACTIONS[-5:]:  # Show last 5 only
            print(f"         ➜ [{t['timestamp'][:19]}] {t['citizen_id']} | "
                  f"{t['bottle_category']} | PHP {t['credited_amount']:.2f} | Ref: {t['reference_no']}")
        print()
