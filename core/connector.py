"""
Universal Intelligence Core - Universal Database Connector
Supports: MongoDB, PostgreSQL, MySQL, SQLite
Auto-detects type from URI or explicit setting
"""

from urllib.parse import urlparse
import re


class UniversalConnector:
    """
    Single interface to any supported database.
    All internal modules talk only to this connector.
    """

    def __init__(self, db_type: str, uri: str, db_name: str = None):
        self.db_type = db_type.lower().replace("postgresql", "postgres")
        self.uri     = uri
        self.db_name = db_name or self._extract_db_name(uri)
        self._client = None   # raw driver client (pymongo MongoClient etc.)
        self._db     = None   # active DB/schema object

    def _extract_db_name(self, uri: str) -> str:
        try:
            parsed = urlparse(uri)
            name = parsed.path.lstrip("/").split("?")[0]
            return name or "uic_db"
        except Exception:
            return "uic_db"

    # ── Connect ───────────────────────────────────────────────────────────────
    def connect(self):
        if self.db_type == "mongodb":
            self._connect_mongo()
        elif self.db_type in ("postgres", "postgresql"):
            self._connect_postgres()
        elif self.db_type == "mysql":
            self._connect_mysql()
        elif self.db_type == "sqlite":
            self._connect_sqlite()
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")

    def _connect_mongo(self):
        from pymongo import MongoClient
        self._client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
        self._client.admin.command("ping")
        self._db = self._client[self.db_name]

    def _connect_postgres(self):
        import psycopg2
        import psycopg2.extras
        self._client = psycopg2.connect(self.uri)
        self._client.autocommit = False
        self._db = self._client

    def _connect_mysql(self):
        import mysql.connector
        parsed = urlparse(self.uri)
        self._client = mysql.connector.connect(
            host=parsed.hostname,
            port=parsed.port or 3306,
            user=parsed.username,
            password=parsed.password,
            database=self.db_name or parsed.path.lstrip("/"),
        )
        self._db = self._client

    def _connect_sqlite(self):
        import sqlite3
        path = self.uri.replace("sqlite:///", "")
        self._client = sqlite3.connect(path, check_same_thread=False)
        self._client.row_factory = sqlite3.Row
        self._db = self._client

    # ── Abstracted operations ─────────────────────────────────────────────────

    def list_collections(self) -> list:
        """Return list of collection/table names."""
        if self.db_type == "mongodb":
            return self._db.list_collection_names()
        elif self.db_type in ("postgres", "postgresql"):
            cur = self._db.cursor()
            cur.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """)
            return [r[0] for r in cur.fetchall()]
        elif self.db_type == "mysql":
            cur = self._db.cursor()
            cur.execute("SHOW TABLES")
            return [r[0] for r in cur.fetchall()]
        elif self.db_type == "sqlite":
            cur = self._db.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            return [r[0] for r in cur.fetchall()]
        return []

    def get_fields(self, collection: str) -> list:
        """Return field/column names for a collection."""
        if self.db_type == "mongodb":
            sample = self._db[collection].find_one()
            return list(sample.keys()) if sample else []
        elif self.db_type in ("postgres", "postgresql"):
            cur = self._db.cursor()
            cur.execute(f"""
                SELECT column_name, data_type FROM information_schema.columns
                WHERE table_name = %s ORDER BY ordinal_position
            """, (collection,))
            return [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
        elif self.db_type == "mysql":
            cur = self._db.cursor()
            cur.execute(f"DESCRIBE `{collection}`")
            return [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
        elif self.db_type == "sqlite":
            cur = self._db.cursor()
            cur.execute(f"PRAGMA table_info({collection})")
            return [{"name": r[1], "type": r[2]} for r in cur.fetchall()]
        return []

    def count(self, collection: str, query: dict = None) -> int:
        query = query or {}
        if self.db_type == "mongodb":
            return self._db[collection].count_documents(query)
        else:
            cur = self._db.cursor()
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            where = ""
            values = []
            if query:
                clauses = [f"{k} = {placeholder}" for k in query]
                where = "WHERE " + " AND ".join(clauses)
                values = list(query.values())
            qt = f"`{collection}`" if self.db_type == "mysql" else collection
            cur.execute(f"SELECT COUNT(*) FROM {qt} {where}", values)
            return cur.fetchone()[0]

    def find(self, collection: str, query: dict = None, limit: int = 100) -> list:
        """Universal search/find."""
        query = query or {}
        if self.db_type == "mongodb":
            docs = self._db[collection].find(query).limit(limit)
            results = []
            for d in docs:
                d["_id"] = str(d["_id"])
                results.append(d)
            return results
        else:
            cur = self._db.cursor()
            qt = f"`{collection}`" if self.db_type == "mysql" else f'"{collection}"'
            if self.db_type == "sqlite":
                qt = collection
            cur.execute(f"SELECT * FROM {qt} LIMIT {limit}")
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]

    def search(self, collection: str, term: str, fields: list, limit: int = 50) -> list:
        """Full-text search across specified fields."""
        if self.db_type == "mongodb":
            regex = {"$regex": term, "$options": "i"}
            query = {"$or": [{f: regex} for f in fields if f != "_id"]}
            docs  = self._db[collection].find(query).limit(limit)
            results = []
            for d in docs:
                d["_id"] = str(d["_id"])
                results.append(d)
            return results
        else:
            cur = self._db.cursor()
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            like_op     = "LIKE" if self.db_type == "sqlite" else "ILIKE"
            clauses     = [f'CAST("{f}" AS TEXT) {like_op} {placeholder}' for f in fields]
            where       = " OR ".join(clauses)
            values      = [f"%{term}%"] * len(fields)
            qt = collection
            cur.execute(f'SELECT * FROM {qt} WHERE {where} LIMIT {limit}', values)
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]

    def insert(self, collection: str, doc: dict) -> str:
        if self.db_type == "mongodb":
            result = self._db[collection].insert_one(doc)
            return str(result.inserted_id)
        else:
            cur = self._db.cursor()
            cols = ", ".join(f'"{k}"' for k in doc)
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            vals_ph = ", ".join([placeholder] * len(doc))
            cur.execute(f'INSERT INTO "{collection}" ({cols}) VALUES ({vals_ph})',
                        list(doc.values()))
            self._db.commit()
            return str(cur.lastrowid)

    def update(self, collection: str, record_id: str, updates: dict):
        if self.db_type == "mongodb":
            from bson import ObjectId
            self._db[collection].update_one(
                {"_id": ObjectId(record_id)}, {"$set": updates}
            )
        else:
            cur = self._db.cursor()
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            sets   = ", ".join(f'"{k}" = {placeholder}' for k in updates)
            values = list(updates.values()) + [record_id]
            pk     = self._get_primary_key(collection)
            cur.execute(f'UPDATE "{collection}" SET {sets} WHERE "{pk}" = {placeholder}', values)
            self._db.commit()

    def delete(self, collection: str, record_id: str):
        if self.db_type == "mongodb":
            from bson import ObjectId
            self._db[collection].delete_one({"_id": ObjectId(record_id)})
        else:
            cur = self._db.cursor()
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            pk  = self._get_primary_key(collection)
            cur.execute(f'DELETE FROM "{collection}" WHERE "{pk}" = {placeholder}', [record_id])
            self._db.commit()

    def create_collection(self, name: str, fields: list = None):
        """Dynamically create a new collection/table."""
        if self.db_type == "mongodb":
            self._db.create_collection(name)
        else:
            placeholder = "?" if self.db_type == "sqlite" else "%s"
            col_defs = ["id SERIAL PRIMARY KEY" if self.db_type != "sqlite"
                        else "id INTEGER PRIMARY KEY AUTOINCREMENT"]
            if fields:
                for f in fields:
                    col_defs.append(f'"{f}" TEXT')
            col_defs.append("created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            cur = self._db.cursor()
            cur.execute(f'CREATE TABLE IF NOT EXISTS "{name}" ({", ".join(col_defs)})')
            self._db.commit()

    def _get_primary_key(self, collection: str) -> str:
        fields = self.get_fields(collection)
        if isinstance(fields[0], dict):
            for f in fields:
                if "id" in f["name"].lower():
                    return f["name"]
            return fields[0]["name"]
        return "id"

    def close(self):
        if self._client:
            try:
                self._client.close()
            except Exception:
                pass
