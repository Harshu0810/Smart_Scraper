import sqlite3
import json
import os
from typing import List, Dict, Optional
from rapidfuzz import fuzz

# Ensure data directory exists
os.makedirs("data", exist_ok=True)
DB_PATH = "data/patterns.db"

class PatternMemory:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._create_table()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _create_table(self):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT NOT NULL,
                signature TEXT NOT NULL,
                fields TEXT NOT NULL,
                selectors TEXT NOT NULL,
                success_count INTEGER DEFAULT 1,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def store_pattern(self, domain: str, signature: Dict, fields: List[str], selectors: Dict):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO patterns (domain, signature, fields, selectors)
            VALUES (?, ?, ?, ?)
        """, (domain, json.dumps(signature), json.dumps(fields), json.dumps(selectors)))

    def update_pattern_usage(self, domain: str):
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            UPDATE patterns
            SET success_count = success_count + 1,
                last_used = CURRENT_TIMESTAMP
            WHERE domain = ?
        """, (domain,))

    def find_similar(self, signature: Dict, threshold=0.7) -> Optional[Dict]:
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT domain, signature, fields, selectors FROM patterns")
            best_sim = 0
        best_pattern = None
        for row in cursor.fetchall():
            stored_sig = json.loads(row[1])
            sim = self._compute_similarity(signature, stored_sig)
            if sim > best_sim and sim >= threshold:
                best_sim = sim
                best_pattern = {
                    "domain": row[0],
                    "fields": json.loads(row[2]),
                    "selectors": json.loads(row[3])
                }
        return best_pattern

    def _compute_similarity(self, sig1: Dict, sig2: Dict) -> float:
        set1_classes = set(sig1.get("classes", []))
        set2_classes = set(sig2.get("classes", []))
        set1_tags = set(sig1.get("tags", []))
        set2_tags = set(sig2.get("tags", []))

        union_classes = set1_classes.union(set2_classes)
        inter_classes = set1_classes.intersection(set2_classes)
        union_tags = set1_tags.union(set2_tags)
        inter_tags = set1_tags.intersection(set2_tags)

        jac_classes = len(inter_classes) / len(union_classes) if union_classes else 0
        jac_tags = len(inter_tags) / len(union_tags) if union_tags else 0

        # Weighted average: classes matter more
        return 0.7 * jac_classes + 0.3 * jac_tags