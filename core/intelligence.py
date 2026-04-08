"""
Universal Intelligence Core - Intelligence Engine
Universal CRUD + lookup for ANY collection/table
Auto-adapts to discovered schema
"""

import json
import csv
import time
from datetime import datetime
from pathlib import Path
from utils.display import (
    hacker_print, print_menu, print_success, print_error,
    print_warning, print_info, prompt, clear_screen, c,
    print_records, print_record_detail
)
from core.banner import show_banner


class IntelligenceEngine:
    def __init__(self, connector, discovery, security):
        self.conn      = connector
        self.disc      = discovery
        self.sec       = security

    # ── Main Menu ─────────────────────────────────────────────────────────────
    def main_menu(self):
        width = 58
        user  = self.sec.current_user
        role  = self.sec.get_role()

        hacker_print(f"  Logged in as: {c('cyan', user)}  |  Role: {c('yellow', role)}  |  "
                     f"DB: {c('green', self.conn.db_type.upper())} → {c('green', self.conn.db_name)}",
                     color="dark")
        print()
        hacker_print("  ── MAIN MENU ────────────────────────────────────────", color="yellow")
        print()
        print(f"  {c('green','[1]')}  Universal Lookup / Search")
        print(f"  {c('green','[2]')}  Browse Collections")
        print(f"  {c('green','[3]')}  Add Record")
        print(f"  {c('green','[4]')}  Edit Record")
        print(f"  {c('green','[5]')}  Delete Record")
        print(f"  {c('green','[6]')}  Schema Map (what's in the DB)")
        print(f"  {c('green','[7]')}  Export Data")
        print(f"  {c('green','[8]')}  Refresh Schema (auto-discover new)")
        print(f"  {c('yellow','[9]')}  User Management")
        print(f"  {c('yellow','[0]')}  Audit Log")
        print(f"  {c('red',   '[X]')}  Logout / Exit")
        print()
        hacker_print("  ────────────────────────────────────────────────────", color="dark")
        choice = input(f"  {c('green','▶')} Command: ").strip().upper()

        if choice == "1":   self.universal_lookup()
        elif choice == "2": self.browse_collections()
        elif choice == "3": self.add_record()
        elif choice == "4": self.edit_record()
        elif choice == "5": self.delete_record()
        elif choice == "6": self.disc.summary(); input("\n  Press Enter...")
        elif choice == "7": self.export_data()
        elif choice == "8":
            hacker_print("\n  [ SCAN ] Refreshing schema...", color="cyan", animate=True)
            self.disc.refresh()
            input("\n  Press Enter...")
        elif choice == "9": self._user_management()
        elif choice == "0": self._audit_menu()
        elif choice == "X": self._exit()

    # ── Universal Lookup ──────────────────────────────────────────────────────
    def universal_lookup(self):
        if not self.sec.require("lookup"):
            return
        clear_screen(); show_banner()
        hacker_print("  ── UNIVERSAL LOOKUP ─────────────────────────────────", color="yellow")
        print()
        hacker_print("  Search across ALL collections simultaneously", color="dark")
        print()

        term = prompt("Search term", required=True)
        self.sec.audit(self.sec.current_user, "LOOKUP", f"Term: '{term}'")

        hacker_print(f"\n  [ SCAN ] Searching '{term}' across all collections...", color="cyan", animate=True)
        time.sleep(0.3)

        total = 0
        for col in self.disc.get_collections():
            fields = self.disc.get_searchable_fields(col)
            if not fields:
                continue
            try:
                results = self.conn.search(col, term, fields, limit=20)
                if results:
                    total += len(results)
                    hacker_print(f"\n  ╔══ {col.upper()} ({'%d result(s)' % len(results)}) ══", color="yellow")
                    print_records(results, col)
            except Exception as e:
                hacker_print(f"  [ WARN ] Skipped '{col}': {e}", color="dark")

        if total == 0:
            hacker_print(f"\n  [ NULL ] No results found for '{term}'", color="red")
        else:
            hacker_print(f"\n  ✔  TOTAL: {total} record(s) found", color="green", bold=True)

        input("\n  Press Enter to continue...")

    # ── Browse Collections ────────────────────────────────────────────────────
    def browse_collections(self):
        if not self.sec.require("lookup"):
            return
        while True:
            clear_screen(); show_banner()
            hacker_print("  ── BROWSE COLLECTIONS ───────────────────────────────", color="yellow")
            collections = self.disc.get_collections()
            print()
            for i, col in enumerate(collections, 1):
                count = 0
                try: count = self.conn.count(col)
                except: pass
                print(f"  {c('green', f'[{i}]')}  {c('cyan', col):<30} {c('dark', str(count) + ' records')}")
            print(f"\n  {c('red','[0]')}  Back")
            print()
            choice = input(f"  {c('green','▶')} Select collection: ").strip()
            if choice == "0": break
            try:
                idx = int(choice) - 1
                col = collections[idx]
                self._browse_single(col)
            except (ValueError, IndexError):
                print_error("Invalid selection.")

    def _browse_single(self, collection: str):
        while True:
            clear_screen(); show_banner()
            hacker_print(f"  ── {collection.upper()} ──────────────────────────────────────", color="yellow")
            print()
            print(f"  {c('green','[1]')}  List All Records")
            print(f"  {c('green','[2]')}  Search in this collection")
            print(f"  {c('green','[3]')}  View Record Detail (by ID)")
            print(f"  {c('red',  '[0]')}  Back")
            print()
            choice = input(f"  {c('green','▶')} Command: ").strip()
            if choice == "0": break
            elif choice == "1":
                limit = prompt("Max records to show", default="50")
                records = self.conn.find(collection, limit=int(limit or 50))
                hacker_print(f"\n  ── {collection.upper()} ({len(records)} records) ──", color="yellow")
                print_records(records, collection)
                self.sec.audit(self.sec.current_user, "BROWSE", f"Collection: {collection}")
                input("\n  Press Enter...")
            elif choice == "2":
                term   = prompt("Search term", required=True)
                fields = self.disc.get_searchable_fields(collection)
                records = self.conn.search(collection, term, fields)
                hacker_print(f"\n  ── RESULTS ({len(records)}) ──", color="yellow")
                print_records(records, collection)
                self.sec.audit(self.sec.current_user, "SEARCH", f"{collection}: '{term}'")
                input("\n  Press Enter...")
            elif choice == "3":
                rec_id = prompt("Record ID", required=True)
                records = self.conn.find(collection, limit=500)
                match = None
                for r in records:
                    rid = str(r.get("_id") or r.get("id") or "")
                    if rid == rec_id:
                        match = r
                        break
                if match:
                    print_record_detail(match, collection)
                    self.sec.audit(self.sec.current_user, "VIEW", f"{collection} ID:{rec_id}")
                else:
                    print_error("Record not found.")
                input("\n  Press Enter...")

    # ── Add Record ────────────────────────────────────────────────────────────
    def add_record(self):
        if not self.sec.require("add"):
            return
        clear_screen(); show_banner()
        hacker_print("  ── ADD RECORD ───────────────────────────────────────", color="yellow")
        collections = self.disc.get_collections()
        for i, col in enumerate(collections, 1):
            print(f"  {c('green', f'[{i}]')}  {col}")
        print(f"  {c('yellow','[N]')}  Create new collection")
        print()
        choice = input(f"  {c('green','▶')} Select: ").strip().upper()

        if choice == "N":
            col_name = prompt("New collection name", required=True)
            hacker_print(f"\n  [ CREATE ] Creating collection '{col_name}'...", color="cyan")
            self.conn.create_collection(col_name)
            self.disc.refresh()
            collection = col_name
        else:
            try:
                collection = collections[int(choice) - 1]
            except (ValueError, IndexError):
                print_error("Invalid."); input("\n  Press Enter..."); return

        fields = self.disc.get_searchable_fields(collection)
        if not fields:
            hacker_print("  No known fields. Enter field names manually.", color="yellow")
            raw = prompt("Field names (comma-separated)", required=True)
            fields = [f.strip() for f in raw.split(",")]

        hacker_print(f"\n  Adding record to '{collection}'", color="cyan")
        hacker_print("  Fill in the fields below (* = required):\n", color="dark")
        doc = {}
        for field in fields:
            if field in ("_id", "id", "created_at", "updated_at"):
                continue
            val = prompt(field)
            if val:
                doc[field] = val

        if not doc:
            print_warning("No data entered.")
            input("\n  Press Enter..."); return

        from datetime import datetime
        doc["created_at"] = datetime.utcnow().isoformat()
        try:
            new_id = self.conn.insert(collection, doc)
            print_success(f"Record created! ID: {new_id}")
            self.sec.audit(self.sec.current_user, "INSERT", f"{collection} ID:{new_id}")
        except Exception as e:
            print_error(f"Failed: {e}")
        input("\n  Press Enter...")

    # ── Edit Record ───────────────────────────────────────────────────────────
    def edit_record(self):
        if not self.sec.require("edit"):
            return
        clear_screen(); show_banner()
        hacker_print("  ── EDIT RECORD ──────────────────────────────────────", color="yellow")
        collections = self.disc.get_collections()
        for i, col in enumerate(collections, 1):
            print(f"  {c('green', f'[{i}]')}  {col}")
        print()
        choice = input(f"  {c('green','▶')} Select collection: ").strip()
        try:
            collection = collections[int(choice) - 1]
        except (ValueError, IndexError):
            print_error("Invalid."); input("\n  Press Enter..."); return

        rec_id = prompt("Record ID to edit", required=True)
        records = self.conn.find(collection, limit=1000)
        existing = None
        for r in records:
            rid = str(r.get("_id") or r.get("id") or "")
            if rid == rec_id:
                existing = r
                break

        if not existing:
            print_error("Record not found.")
            input("\n  Press Enter..."); return

        print_record_detail(existing, collection)
        hacker_print("\n  Enter new values (leave blank to keep current):\n", color="dark")

        updates = {}
        for k, v in existing.items():
            if k in ("_id", "id", "created_at"):
                continue
            new_val = prompt(k, default=str(v) if v else None)
            if new_val and new_val != str(v):
                updates[k] = new_val

        if not updates:
            print_warning("Nothing changed.")
            input("\n  Press Enter..."); return

        from datetime import datetime
        updates["updated_at"] = datetime.utcnow().isoformat()
        try:
            self.conn.update(collection, rec_id, updates)
            print_success("Record updated!")
            self.sec.audit(self.sec.current_user, "UPDATE", f"{collection} ID:{rec_id}")
        except Exception as e:
            print_error(f"Failed: {e}")
        input("\n  Press Enter...")

    # ── Delete Record ─────────────────────────────────────────────────────────
    def delete_record(self):
        if not self.sec.require("delete"):
            return
        clear_screen(); show_banner()
        hacker_print("  ── DELETE RECORD ────────────────────────────────────", color="yellow")
        collections = self.disc.get_collections()
        for i, col in enumerate(collections, 1):
            print(f"  {c('green', f'[{i}]')}  {col}")
        print()
        choice = input(f"  {c('green','▶')} Select collection: ").strip()
        try:
            collection = collections[int(choice) - 1]
        except (ValueError, IndexError):
            print_error("Invalid."); input("\n  Press Enter..."); return

        rec_id  = prompt("Record ID to delete", required=True)
        confirm = input(f"  {c('red','⚠  CONFIRM DELETE')} {rec_id} from '{collection}'? (YES/no): ").strip()
        if confirm.upper() != "YES":
            hacker_print("  Cancelled.", color="yellow")
            input("\n  Press Enter..."); return
        try:
            self.conn.delete(collection, rec_id)
            print_success("Record deleted.")
            self.sec.audit(self.sec.current_user, "DELETE", f"{collection} ID:{rec_id}")
        except Exception as e:
            print_error(f"Failed: {e}")
        input("\n  Press Enter...")

    # ── Export ────────────────────────────────────────────────────────────────
    def export_data(self):
        if not self.sec.require("export"):
            return
        clear_screen(); show_banner()
        hacker_print("  ── EXPORT DATA ──────────────────────────────────────", color="yellow")
        collections = self.disc.get_collections()
        for i, col in enumerate(collections, 1):
            print(f"  {c('green', f'[{i}]')}  {col}")
        print(f"  {c('yellow','[A]')}  Export ALL collections")
        print()
        choice = input(f"  {c('green','▶')} Select: ").strip().upper()

        fmt = prompt("Format (json/csv)", default="json")
        export_dir = Path("exports")
        export_dir.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        if choice == "A":
            targets = collections
        else:
            try:
                targets = [collections[int(choice) - 1]]
            except (ValueError, IndexError):
                print_error("Invalid."); input("\n  Press Enter..."); return

        for col in targets:
            records = self.conn.find(col, limit=10000)
            fname   = export_dir / f"{col}_{ts}.{fmt}"
            if fmt == "json":
                with open(fname, "w") as f:
                    json.dump(records, f, indent=2, default=str)
            else:
                if records:
                    with open(fname, "w", newline="") as f:
                        writer = csv.DictWriter(f, fieldnames=records[0].keys())
                        writer.writeheader()
                        writer.writerows(records)
            print_success(f"Exported: {fname}")
            self.sec.audit(self.sec.current_user, "EXPORT", f"{col} → {fname}")

        input("\n  Press Enter...")

    # ── User Management ───────────────────────────────────────────────────────
    def _user_management(self):
        while True:
            clear_screen(); show_banner()
            hacker_print("  ── USER MANAGEMENT ──────────────────────────────────", color="yellow")
            print(f"\n  {c('green','[1]')}  List Users")
            print(f"  {c('green','[2]')}  Add User")
            print(f"  {c('red',  '[0]')}  Back")
            print()
            choice = input(f"  {c('green','▶')} Command: ").strip()
            if choice == "0": break
            elif choice == "1": self.sec.list_users(); input("\n  Press Enter...")
            elif choice == "2": self.sec.add_user(); input("\n  Press Enter...")

    # ── Audit ─────────────────────────────────────────────────────────────────
    def _audit_menu(self):
        if not self.sec.require("view_audit"):
            return
        clear_screen(); show_banner()
        self.sec.view_audit_log(limit=100)
        input("\n  Press Enter...")

    # ── Exit ──────────────────────────────────────────────────────────────────
    def _exit(self):
        self.sec.logout()
        hacker_print("\n  Session terminated. Goodbye.\n", color="red", bold=True)
        self.conn.close()
        import sys; sys.exit(0)
