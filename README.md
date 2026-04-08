# Universal Intelligence Core v2.0

---

## 🏗️ ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────┐
│               Universal Intelligence System            │
│                      main.py                            │
└────────────────────────┬────────────────────────────────┘
                         │
         ┌───────────────┼───────────────────┐
         │               │                   │
         ▼               ▼                   ▼
  ┌─────────────┐ ┌─────────────┐   ┌──────────────────┐
  │  Security   │ │  Universal  │   │   Intelligence   │
  │  Manager   │ │  Connector  │   │     Engine       │
  │             │ │             │   │                  │
  │ • Auth      │ │ • MongoDB   │   │ • Lookup         │
  │ • Roles     │ │ • PostgreSQL│   │ • Browse         │
  │ • Sessions  │ │ • MySQL     │   │ • Add/Edit/Delete│
  │ • Audit Log │ │ • SQLite    │   │ • Export         │
  └─────────────┘ └──────┬──────┘   └──────────────────┘
                         │
                         ▼
                ┌──────────────────┐
                │  Schema          │
                │  Discovery       │
                │                  │
                │ • Auto-detect    │
                │   all tables     │
                │ • Self-register  │
                │   new fields     │
                │ • Cache schema   │
                └──────────────────┘
```

---

## 📁 PROJECT STRUCTURE

```
Universal_v2/
├── main.py                  ← Entry point
├── requirements.txt
├── core/
│   ├── banner.py            ← Dynamic hacker banner (fits any screen)
│   ├── connector.py         ← Universal DB connector (Mongo/PG/MySQL/SQLite)
│   ├── discovery.py         ← Schema auto-discovery + self-registration
│   ├── intelligence.py      ← Universal CRUD + lookup engine
│   └── security.py          ← Auth, roles, sessions, audit log
└── utils/
    └── display.py           ← Hacker-style terminal UI
```

---

## 🔐 SECURITY FEATURES

| Feature               | Detail                                              |
|-----------------------|-----------------------------------------------------|
| Password Hashing      | PBKDF2-HMAC-SHA256, 200,000 iterations + salt       |
| Brute-Force Protection| 5 attempts → 5-minute lockout                      |
| Role-Based Access     | admin / analyst / viewer                            |
| Audit Logging         | Every action logged with user + timestamp           |
| Session Tokens        | UUID session ID per login                           |
| Field Masking         | password/hash/salt fields hidden from display       |
| Secure Comparison     | `hmac.compare_digest` prevents timing attacks       |

### Roles & Permissions
| Permission     | admin | analyst | viewer |
|----------------|-------|---------|--------|
| lookup         | ✔     | ✔       | ✔      |
| add            | ✔     | ✔       | ✗      |
| edit           | ✔     | ✔       | ✗      |
| delete         | ✔     | ✗       | ✗      |
| export         | ✔     | ✔       | ✗      |
| manage_users   | ✔     | ✗       | ✗      |
| view_audit     | ✔     | ✗       | ✗      |

---

## 🔌 DATABASE SUPPORT

| Database   | URI Format                                        |
|------------|---------------------------------------------------|
| MongoDB    | `mongodb://localhost:27017/`                      |
| MongoDB Atlas | `mongodb+srv://user:pass@cluster.mongodb.net/` |
| PostgreSQL | `postgresql://user:pass@localhost:5432/dbname`    |
| MySQL      | `mysql://user:pass@localhost:3306/dbname`         |
| SQLite     | `sqlite:///path/to/file.db`                       |

---

## 🧠 SCHEMA DISCOVERY

On every connection, the system:
1. Scans all tables/collections automatically
2. Compares to previously known schema (cached in `~/.Universal/`)
3. Detects and announces any **new collections** or **new fields**
4. **Self-registers** them — they instantly appear in the UI
5. You never need to manually configure the system for a new DB

---

## ⚙️ SETUP

```bash
# 1. Install dependencies (only what your DB needs)
pip install pymongo           # for MongoDB
pip install psycopg2-binary   # for PostgreSQL
pip install mysql-connector-python  # for MySQL

# 2. Run the system
python main.py

# 3. First run: creates your admin account
# 4. Select your DB type and enter connection URI
# 5. System auto-discovers your schema and you're in
```

---

## 🚀 NEXT STEPS (API Layer)

When ready to expose as a REST API for web/mobile:

```bash
pip install fastapi uvicorn
```

```python
# api.py
from fastapi import FastAPI, Depends
from core.connector import UniversalConnector
from core.discovery import SchemaDiscovery

app = FastAPI(title="Universal API")

@app.get("/search")
def search(q: str, collection: str):
    # connect, discover, search
    ...

@app.get("/collections")
def list_collections():
    ...
```

---

*Universal Intelligence Core — Connect anything. Discover everything.*
