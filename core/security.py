"""
Universal Intelligence Core - Security Manager
- Login with hashed passwords
- Role-based access (admin, analyst, viewer)
- Session tokens
- Audit logging
- Brute-force protection
- Activity log
"""

import hashlib
import hmac
import os
import json
import time
import uuid
import getpass
from datetime import datetime
from pathlib import Path
from utils.display import hacker_print, prompt, print_error, print_warning, print_success, clear_screen
from core.banner import show_banner, c

# ── Config ─────────────────────────────────────────────────────────────────────
SECURITY_DIR   = Path.home() / ".uic"
USERS_FILE     = SECURITY_DIR / "users.json"
AUDIT_FILE     = SECURITY_DIR / "audit.log"
MAX_ATTEMPTS   = 5
LOCKOUT_TIME   = 300  # seconds

ROLES = {
    "admin":    {"lookup", "add", "edit", "delete", "export", "manage_users", "view_audit"},
    "analyst":  {"lookup", "add", "edit", "export"},
    "viewer":   {"lookup"},
}

class SecurityManager:
    def __init__(self):
        SECURITY_DIR.mkdir(exist_ok=True)
        self._load_users()
        self.current_user = None
        self.session_id   = None
        self._failed_attempts = {}

    # ── Password hashing ─────────────────────────────────────────────────────
    def _hash_password(self, password: str, salt: str = None) -> tuple:
        if not salt:
            salt = uuid.uuid4().hex
        key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000)
        return key.hex(), salt

    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        key, _ = self._hash_password(password, salt)
        return hmac.compare_digest(key, stored_hash)

    # ── User store ────────────────────────────────────────────────────────────
    def _load_users(self):
        if USERS_FILE.exists():
            with open(USERS_FILE) as f:
                self.users = json.load(f)
        else:
            self.users = {}
            self._create_default_admin()

    def _save_users(self):
        with open(USERS_FILE, "w") as f:
            json.dump(self.users, f, indent=2)

    def _create_default_admin(self):
        hacker_print("\n  [ SETUP ] First-time setup — Create admin account", color="yellow")
        username = prompt("Admin username", required=True)
        while True:
            password = getpass.getpass("  Admin password: ")
            confirm  = getpass.getpass("  Confirm password: ")
            if password == confirm and len(password) >= 8:
                break
            print_error("Passwords don't match or too short (min 8 chars).")

        hashed, salt = self._hash_password(password)
        self.users[username] = {
            "hash": hashed, "salt": salt,
            "role": "admin",
            "created_at": datetime.utcnow().isoformat(),
            "last_login": None,
        }
        self._save_users()
        print_success(f"Admin account '{username}' created.")
        self.audit("SYSTEM", "ADMIN_CREATED", f"Admin user '{username}' created")

    # ── Authentication ────────────────────────────────────────────────────────
    def authenticate(self) -> bool:
        clear_screen()
        show_banner()
        hacker_print("  ── AUTHENTICATION REQUIRED ─────────────────────────", color="yellow")
        hacker_print("  UNAUTHORIZED ACCESS IS MONITORED AND LOGGED\n", color="red")

        for attempt in range(1, MAX_ATTEMPTS + 1):
            username = prompt("Username", required=True)
            password = getpass.getpass("  Password: ")

            ip_key = username
            now = time.time()

            # Lockout check
            if ip_key in self._failed_attempts:
                fa = self._failed_attempts[ip_key]
                if fa["count"] >= MAX_ATTEMPTS and (now - fa["last"]) < LOCKOUT_TIME:
                    remaining = int(LOCKOUT_TIME - (now - fa["last"]))
                    print_error(f"Account locked. Try again in {remaining}s.")
                    self.audit(username, "LOCKOUT", "Too many failed attempts")
                    return False

            user = self.users.get(username)
            if user and self._verify_password(password, user["hash"], user["salt"]):
                self.current_user = username
                self.session_id   = uuid.uuid4().hex
                self.users[username]["last_login"] = datetime.utcnow().isoformat()
                self._save_users()
                if ip_key in self._failed_attempts:
                    del self._failed_attempts[ip_key]
                self.audit(username, "LOGIN", f"Session {self.session_id}")
                return True
            else:
                # Track failures
                if ip_key not in self._failed_attempts:
                    self._failed_attempts[ip_key] = {"count": 0, "last": 0}
                self._failed_attempts[ip_key]["count"] += 1
                self._failed_attempts[ip_key]["last"] = now
                left = MAX_ATTEMPTS - attempt
                print_error(f"Invalid credentials. {left} attempt(s) remaining.")
                self.audit(username, "FAILED_LOGIN", f"Attempt {attempt}")
                time.sleep(1)

        return False

    # ── Permission check ──────────────────────────────────────────────────────
    def can(self, action: str) -> bool:
        if not self.current_user:
            return False
        role = self.users[self.current_user]["role"]
        return action in ROLES.get(role, set())

    def require(self, action: str):
        if not self.can(action):
            print_error(f"Permission denied: '{action}' requires higher access level.")
            return False
        return True

    def get_role(self) -> str:
        if self.current_user:
            return self.users[self.current_user]["role"]
        return "none"

    # ── Audit logging ─────────────────────────────────────────────────────────
    def audit(self, user: str, event: str, detail: str = ""):
        entry = {
            "ts":     datetime.utcnow().isoformat(),
            "user":   user,
            "event":  event,
            "detail": detail,
        }
        with open(AUDIT_FILE, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def view_audit_log(self, limit=50):
        hacker_print("\n  ── AUDIT LOG ────────────────────────────────────────", color="yellow")
        if not AUDIT_FILE.exists():
            hacker_print("  (No audit records found)", color="dark")
            return
        lines = AUDIT_FILE.read_text().strip().split("\n")
        for line in lines[-limit:]:
            try:
                e = json.loads(line)
                ts     = c("dark", e["ts"])
                user   = c("cyan", f"{e['user']:<12}")
                event  = c("yellow", f"{e['event']:<20}")
                detail = c("green", e.get("detail",""))
                print(f"  {ts}  {user}  {event}  {detail}")
            except Exception:
                pass

    # ── User management ───────────────────────────────────────────────────────
    def add_user(self):
        if not self.require("manage_users"):
            return
        hacker_print("\n  ── ADD USER ─────────────────────────────────────────", color="yellow")
        username = prompt("Username",       required=True)
        if username in self.users:
            print_error("Username already exists.")
            return
        password = getpass.getpass("  Password: ")
        role     = prompt("Role (admin/analyst/viewer)", default="viewer")
        if role not in ROLES:
            print_error("Invalid role.")
            return
        hashed, salt = self._hash_password(password)
        self.users[username] = {
            "hash": hashed, "salt": salt, "role": role,
            "created_at": datetime.utcnow().isoformat(), "last_login": None
        }
        self._save_users()
        self.audit(self.current_user, "USER_CREATED", f"Created user '{username}' with role '{role}'")
        print_success(f"User '{username}' created with role '{role}'.")

    def list_users(self):
        if not self.require("manage_users"):
            return
        hacker_print("\n  ── USERS ────────────────────────────────────────────", color="yellow")
        hacker_print(f"  {'USERNAME':<20} {'ROLE':<12} {'LAST LOGIN'}", color="dark")
        hacker_print("  " + "─" * 55, color="dark")
        for name, data in self.users.items():
            uname = c("cyan", f"{name:<20}")
            role  = c("yellow", f"{data['role']:<12}")
            last  = c("green", data.get("last_login") or "never")
            print(f"  {uname} {role} {last}")

    def logout(self):
        self.audit(self.current_user, "LOGOUT", f"Session {self.session_id}")
        self.current_user = None
        self.session_id   = None
