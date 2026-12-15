"""
notify.py - Team Syntax Terrorists
In-app notification centre: alerts for high-risk suppliers, decisions and imports.
"""
import sqlite3
from datetime import datetime

DB_FILE = "suppliers.db"
ICONS = {"alert": "🚨", "success": "✅", "warning": "📄", "info": "🛰️", "danger": "❌"}
COLORS = {"alert": "#ff3b5c", "success": "#22ff88", "warning": "#ffb020", "info": "#00e5ff", "danger": "#ff3b5c"}


def _conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, title TEXT, message TEXT,
        supplier_id INTEGER, created_at TEXT)""")
    conn.execute("CREATE TABLE IF NOT EXISTS notif_seen (username TEXT PRIMARY KEY, last_id INTEGER)")
    return conn


def add(kind, title, message, supplier_id=None):
    conn = _conn()
    conn.execute("INSERT INTO notifications (kind, title, message, supplier_id, created_at) VALUES (?,?,?,?,?)",
                 (kind, title, message, supplier_id, datetime.now().strftime("%d %b, %H:%M")))
    conn.commit()
    conn.close()


def latest(limit=50):
    conn = _conn()
    rows = conn.execute("SELECT * FROM notifications ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def _last_seen(username):
    conn = _conn()
    row = conn.execute("SELECT last_id FROM notif_seen WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row[0] if row else 0


def unread_count(username):
    conn = _conn()
    n = conn.execute("SELECT COUNT(*) FROM notifications WHERE id > ?", (_last_seen(username),)).fetchone()[0]
    conn.close()
    return n


def mark_all_read(username):
    conn = _conn()
    top = conn.execute("SELECT COALESCE(MAX(id), 0) FROM notifications").fetchone()[0]
    conn.execute("INSERT INTO notif_seen VALUES (?, ?) ON CONFLICT(username) DO UPDATE SET last_id = excluded.last_id",
                 (username, top))
    conn.commit()
    conn.close()


def is_unread(note, username):
    return note["id"] > _last_seen(username)


# ---- ready-made events ----

def supplier_added(s, by):
    if s["risk_level"] == "High":
        add("alert", "High-risk supplier detected",
            f"{s['name']} scored {s['risk_score']}/100. {s['risk_reasons'][0] if s['risk_reasons'] else ''}", s["id"])
    else:
        add("info", "New supplier registered",
            f"{s['name']} added by {by} · {s['risk_level']} risk ({s['risk_score']}/100)", s["id"])


def decision_made(s, status, by, note=""):
    kind = {"Approved": "success", "Rejected": "danger", "Documents Requested": "warning"}.get(status, "info")
    extra = f" · “{note}”" if note else ""
    add(kind, f"Supplier {status.lower()}", f"{s['name']} was {status.lower()} by {by}{extra}", s["id"])


def suppliers_imported(count, high, by):
    add("alert" if high else "info", "Excel import complete",
        f"{by} imported {count} suppliers · {high} flagged High risk")
