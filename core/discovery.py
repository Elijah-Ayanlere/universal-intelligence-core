"""
Universal Intelligence Core - Schema Discovery Engine
- Auto-discovers all collections/tables
- Detects new fields/columns not previously seen
- Self-registers new structures
- Persists known schema locally
"""

import json
import time
from pathlib import Path
from datetime import datetime
from utils.display import hacker_print, print_success, print_warning, c

SCHEMA_CACHE = Path.home() / ".uic" / "schema_cache.json"


class SchemaDiscovery:
    def __init__(self, connector):
        self.connector   = connector
        self.schema      = {}       # { collection: [field, ...] }
        self.known       = {}       # previously seen schema
        self.new_found   = []       # newly discovered items
        self._load_cache()

    def _load_cache(self):
        if SCHEMA_CACHE.exists():
            with open(SCHEMA_CACHE) as f:
                self.known = json.load(f)

    def _save_cache(self):
        SCHEMA_CACHE.parent.mkdir(exist_ok=True)
        with open(SCHEMA_CACHE, "w") as f:
            json.dump(self.schema, f, indent=2)

    # ── Full discovery ────────────────────────────────────────────────────────
    def discover(self) -> dict:
        collections = self.connector.list_collections()
        self.new_found = []

        for col in collections:
            try:
                fields = self.connector.get_fields(col)
                field_names = [f["name"] if isinstance(f, dict) else f for f in fields]

                # Detect new collection
                if col not in self.known:
                    self.new_found.append({"type": "collection", "name": col})
                    hacker_print(f"  [ NEW ] Collection discovered: {col}", color="yellow")
                else:
                    # Detect new fields
                    prev_fields = set(self.known[col])
                    for fname in field_names:
                        if fname not in prev_fields:
                            self.new_found.append({"type": "field", "collection": col, "name": fname})
                            hacker_print(f"  [ NEW ] Field in '{col}': {fname}", color="cyan")

                self.schema[col] = field_names

            except Exception as e:
                hacker_print(f"  [ WARN ] Could not scan '{col}': {e}", color="yellow")

        self._save_cache()
        self._report_new()
        return self.schema

    def _report_new(self):
        if self.new_found:
            print()
            hacker_print(f"  ✔  {len(self.new_found)} NEW STRUCTURE(S) DISCOVERED AND REGISTERED",
                         color="yellow", bold=True)
        else:
            hacker_print("  ✔  Schema up to date — no new structures found", color="green")

    # ── Live refresh ──────────────────────────────────────────────────────────
    def refresh(self):
        """Re-scan schema and auto-register anything new."""
        prev = {k: set(v) for k, v in self.schema.items()}
        self.discover()
        for col, fields in self.schema.items():
            if col not in prev:
                print_success(f"New collection registered: '{col}'")
            else:
                for f in fields:
                    if f not in prev[col]:
                        print_success(f"New field registered in '{col}': '{f}'")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def get_collections(self) -> list:
        return list(self.schema.keys())

    def get_fields(self, collection: str) -> list:
        return self.schema.get(collection, [])

    def get_searchable_fields(self, collection: str) -> list:
        """Return fields that are good candidates for text search."""
        skip = {"id", "_id", "created_at", "updated_at", "password", "hash", "salt"}
        return [f for f in self.get_fields(collection) if f.lower() not in skip]

    def summary(self):
        """Print schema summary."""
        hacker_print("\n  ── SCHEMA MAP ───────────────────────────────────────", color="yellow")
        for col, fields in self.schema.items():
            count = 0
            try:
                count = self.connector.count(col)
            except Exception:
                pass
            hacker_print(f"\n  {'📁'} {col}", color="cyan", bold=True)
            hacker_print(f"     Records: {count}", color="dark")
            hacker_print(f"     Fields:  {', '.join(fields[:8])}{'...' if len(fields)>8 else ''}",
                         color="dark")
