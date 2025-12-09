import time
import json
import sqlite3
from pathlib import Path
from typing import Optional, Sequence


class SQLWrapper:

    def __init__(self, db_path: Path, log_path: Optional[Path] = None):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

        if log_path is None:
            self.log_path = db_path.with_name(db_path.stem + "_log.jsonl")
        else:
            self.log_path = Path(log_path)

    def execute(
        self,
        sql: str,
        params: Optional[Sequence] = None,
        fetch: bool = True,
    ):
        start = time.time()

        if params is None:
            self.cursor.execute(sql)
        else:
            self.cursor.execute(sql, params)

        rows = self.cursor.fetchall() if fetch else []
        elapsed_ms = (time.time() - start) * 1000

        self._log_event(sql, rows, elapsed_ms)

        return rows

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

    def _log_event(self, sql: str, rows, elapsed_ms: float):
        tables = self._extract_tables(sql)

        event = {
            "timestamp": time.time(),
            "sql": sql.strip(),
            "tables": tables,
            "rows_returned": len(rows),
            "execution_ms": round(elapsed_ms, 3),
        }

        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def _extract_tables(self, sql: str):

        sql_lower = sql.lower()
        tokens = sql_lower.replace(",", " ").split()

        tables = []
        for i, token in enumerate(tokens):
            if token in ("from", "join") and i + 1 < len(tokens):
                tables.append(tokens[i + 1].strip('"'))

        return list(set(tables))
