"""SQLite storage: projects, competitor videos, every generation attempt and a small cache."""
import json
import sqlite3
import time
from pathlib import Path

from database.models import SCHEMA


class DB:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = str(path)
        with self.open() as c:
            c.executescript(SCHEMA)

    def open(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.path, timeout=30)
        c.row_factory = sqlite3.Row
        return c

    def rows(self, sql: str, *a) -> list[dict]:
        c = self.open()
        try:
            return [dict(r) for r in c.execute(sql, a)]
        finally:
            c.close()

    def put(self, table: str, row: dict) -> int:
        row = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()}
        c = self.open()
        try:
            with c:
                return c.execute(f"INSERT OR REPLACE INTO {table}({','.join(row)}) VALUES({','.join('?' * len(row))})", list(row.values())).lastrowid
        finally:
            c.close()

    def change(self, table: str, where: dict, **row) -> None:
        row = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()}
        c = self.open()
        try:
            with c:
                c.execute(f"UPDATE {table} SET {','.join(k + '=?' for k in row)} WHERE {' AND '.join(k + '=?' for k in where)}", [*row.values(), *where.values()])
        finally:
            c.close()

    def project(self, pid: int) -> dict | None:
        r = self.rows("SELECT * FROM projects WHERE id=?", pid)
        return r[0] if r else None

    def cached(self, key: str, hours: float):
        r = self.rows("SELECT value, at FROM cache WHERE key=?", key)
        return json.loads(r[0]["value"]) if r and time.time() - r[0]["at"] < hours * 3600 else None

    def cache(self, key: str, value) -> None:
        self.put("cache", {"key": key, "value": json.dumps(value, ensure_ascii=False), "at": time.time()})
