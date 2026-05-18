import sqlite3
import json
from datetime import datetime

DB_PATH = "audit.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            auditor_name TEXT NOT NULL,
            scope TEXT,
            status TEXT DEFAULT 'em_andamento',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            finished_at TEXT
        );

        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            audit_id INTEGER NOT NULL,
            control_id TEXT NOT NULL,
            control_name TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT NOT NULL,
            evidence TEXT,
            observation TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (audit_id) REFERENCES audits(id)
        );
    """)

    conn.commit()
    conn.close()

def create_audit(company_name, auditor_name, scope):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO audits (company_name, auditor_name, scope) VALUES (?, ?, ?)",
        (company_name, auditor_name, scope)
    )
    audit_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return audit_id

def save_response(audit_id, control_id, control_name, category, status, evidence, observation):
    conn = get_connection()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT id FROM responses WHERE audit_id = ? AND control_id = ?",
        (audit_id, control_id)
    ).fetchone()

    if existing:
        cursor.execute("""
            UPDATE responses
            SET status=?, evidence=?, observation=?, created_at=datetime('now','localtime')
            WHERE audit_id=? AND control_id=?
        """, (status, evidence, observation, audit_id, control_id))
    else:
        cursor.execute("""
            INSERT INTO responses (audit_id, control_id, control_name, category, status, evidence, observation)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (audit_id, control_id, control_name, category, status, evidence, observation))

    conn.commit()
    conn.close()

def get_audit(audit_id):
    conn = get_connection()
    audit = conn.execute("SELECT * FROM audits WHERE id = ?", (audit_id,)).fetchone()
    conn.close()
    return dict(audit) if audit else None

def get_all_audits():
    conn = get_connection()
    audits = conn.execute("SELECT * FROM audits ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(a) for a in audits]

def get_responses(audit_id):
    conn = get_connection()
    responses = conn.execute(
        "SELECT * FROM responses WHERE audit_id = ? ORDER BY category, control_id",
        (audit_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in responses]

def finish_audit(audit_id):
    conn = get_connection()
    conn.execute(
        "UPDATE audits SET status='concluida', finished_at=datetime('now','localtime') WHERE id=?",
        (audit_id,)
    )
    conn.commit()
    conn.close()

def get_audit_summary(audit_id):
    responses = get_responses(audit_id)
    total = len(responses)
    if total == 0:
        return {}

    status_counts = {"conforme": 0, "parcialmente_conforme": 0, "nao_conforme": 0, "nao_aplicavel": 0}
    by_category = {}

    for r in responses:
        status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1
        cat = r["category"]
        if cat not in by_category:
            by_category[cat] = {"conforme": 0, "parcialmente_conforme": 0, "nao_conforme": 0, "nao_aplicavel": 0, "total": 0}
        by_category[cat][r["status"]] = by_category[cat].get(r["status"], 0) + 1
        by_category[cat]["total"] += 1

    applicable = total - status_counts.get("nao_aplicavel", 0)
    conformidade = round(
        ((status_counts.get("conforme", 0) + status_counts.get("parcialmente_conforme", 0) * 0.5) / applicable * 100)
        if applicable > 0 else 0, 1
    )

    for cat in by_category:
        cat_applicable = by_category[cat]["total"] - by_category[cat].get("nao_aplicavel", 0)
        by_category[cat]["conformidade"] = round(
            ((by_category[cat].get("conforme", 0) + by_category[cat].get("parcialmente_conforme", 0) * 0.5) / cat_applicable * 100)
            if cat_applicable > 0 else 0, 1
        )

    nc_criticas = [r for r in responses if r["status"] == "nao_conforme"]

    return {
        "total": total,
        "status_counts": status_counts,
        "conformidade_geral": conformidade,
        "by_category": by_category,
        "nc_criticas": nc_criticas
    }
