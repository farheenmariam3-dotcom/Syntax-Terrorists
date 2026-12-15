"""
database.py - Team Syntax Terrorists (owner: Mariam)
Saves suppliers and users in SQLite, checks logins, records decisions,
and gives numbers for the dashboard.
"""
import sqlite3
import json
import hashlib
from datetime import datetime

from risk_engine import assess_risk

DB_FILE = "suppliers.db"

# Fields that a person fills in (everything else is calculated)
INPUT_FIELDS = [
    "name", "contact_person", "email", "phone", "registration_number",
    "category", "location",
    "gst_submitted", "license_submitted", "certifications_submitted",
    "on_time_delivery_pct", "quality_rating", "quality_complaints",
    "financial_stability", "compliance_status",
]
BOOL_FIELDS = ["gst_submitted", "license_submitted", "certifications_submitted"]
EMPTY_FILTER_VALUES = (None, "", "All", "all")


# ---------- helpers ----------

def _connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def _hash(password):
    return hashlib.sha256(str(password).encode()).hexdigest()


def _clean(data):
    """Keep only the input fields and give them the right types."""
    s = {}
    for f in INPUT_FIELDS:
        s[f] = data.get(f)
    for f in BOOL_FIELDS:
        s[f] = bool(s[f])
    s["on_time_delivery_pct"] = float(s["on_time_delivery_pct"] or 0)
    s["quality_rating"] = float(s["quality_rating"] or 0)
    s["quality_complaints"] = int(s["quality_complaints"] or 0)
    s["financial_stability"] = s["financial_stability"] or "Average"
    s["compliance_status"] = s["compliance_status"] or "Partial"
    for f in ["name", "contact_person", "email", "phone",
              "registration_number", "category", "location"]:
        s[f] = (s[f] or "").strip() if isinstance(s[f], str) else (s[f] or "")
    return s


def _add_risk(s):
    """Run Ritika's risk engine and attach the result."""
    risk = assess_risk(s)
    s["risk_score"] = int(risk.get("score", 0))
    s["risk_level"] = risk.get("level", "Low")
    s["risk_reasons"] = json.dumps(risk.get("reasons", []))
    return s


def _row_to_dict(row):
    d = dict(row)
    for f in BOOL_FIELDS:
        d[f] = bool(d[f])
    try:
        d["risk_reasons"] = json.loads(d["risk_reasons"] or "[]")
    except (TypeError, ValueError):
        d["risk_reasons"] = []
    return d


# ---------- setup ----------

def init_db():
    conn = _connect()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )""")
    c.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, contact_person TEXT, email TEXT, phone TEXT,
            registration_number TEXT, category TEXT, location TEXT,
            gst_submitted INTEGER DEFAULT 0,
            license_submitted INTEGER DEFAULT 0,
            certifications_submitted INTEGER DEFAULT 0,
            on_time_delivery_pct REAL DEFAULT 0,
            quality_rating REAL DEFAULT 0,
            quality_complaints INTEGER DEFAULT 0,
            financial_stability TEXT, compliance_status TEXT,
            risk_score INTEGER, risk_level TEXT, risk_reasons TEXT,
            status TEXT DEFAULT 'Pending',
            decision_note TEXT, decided_by TEXT, created_at TEXT
        )""")
    for username, password, role in [("admin", "admin123", "admin"),
                                     ("manager", "manager123", "manager")]:
        c.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?)",
                  (username, _hash(password), role))
    conn.commit()
    count = c.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0]
    conn.close()

    # Load Ritika's demo suppliers the first time
    if count == 0:
        try:
            from seed_data import SUPPLIERS
            for s in SUPPLIERS:
                add_supplier(s)
        except ImportError:
            pass


# ---------- login & users ----------

def check_login(username, password):
    conn = _connect()
    row = conn.execute(
        "SELECT username, role FROM users WHERE username = ? AND password_hash = ?",
        ((username or "").strip(), _hash(password))).fetchone()
    conn.close()
    return dict(row) if row else None


def list_users():
    conn = _connect()
    rows = conn.execute("SELECT username, role FROM users ORDER BY username").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_user(username, password, role):
    """Returns True if added, False if the username already exists."""
    if role not in ("admin", "manager"):
        role = "manager"
    conn = _connect()
    try:
        conn.execute("INSERT INTO users VALUES (?, ?, ?)",
                     (username.strip(), _hash(password), role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# ---------- suppliers ----------

def add_supplier(data):
    s = _add_risk(_clean(data))
    s["status"] = data.get("status") or "Pending"
    s["decision_note"] = data.get("decision_note", "")
    s["decided_by"] = data.get("decided_by", "")
    s["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    cols = list(s.keys())
    conn = _connect()
    cur = conn.execute(
        f"INSERT INTO suppliers ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
        [s[c] for c in cols])
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_supplier(supplier_id):
    conn = _connect()
    row = conn.execute("SELECT * FROM suppliers WHERE id = ?", (supplier_id,)).fetchone()
    conn.close()
    return _row_to_dict(row) if row else None


def update_supplier(supplier_id, data):
    current = get_supplier(supplier_id)
    if not current:
        return False
    merged = {f: current.get(f) for f in INPUT_FIELDS}
    merged.update({k: v for k, v in data.items() if k in INPUT_FIELDS})
    s = _add_risk(_clean(merged))
    cols = list(s.keys())
    conn = _connect()
    conn.execute(
        f"UPDATE suppliers SET {', '.join(c + ' = ?' for c in cols)} WHERE id = ?",
        [s[c] for c in cols] + [supplier_id])
    conn.commit()
    conn.close()
    return True


def list_suppliers(search=None, category=None, risk_level=None, status=None):
    sql = "SELECT * FROM suppliers WHERE 1=1"
    params = []
    if search not in EMPTY_FILTER_VALUES:
        sql += (" AND (LOWER(name) LIKE ? OR LOWER(registration_number) LIKE ?"
                " OR LOWER(location) LIKE ?)")
        term = f"%{search.strip().lower()}%"
        params += [term, term, term]
    if category not in EMPTY_FILTER_VALUES:
        sql += " AND category = ?"
        params.append(category)
    if risk_level not in EMPTY_FILTER_VALUES:
        sql += " AND risk_level = ?"
        params.append(risk_level)
    if status not in EMPTY_FILTER_VALUES:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY id DESC"
    conn = _connect()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def set_decision(supplier_id, status, note, decided_by):
    conn = _connect()
    conn.execute(
        "UPDATE suppliers SET status = ?, decision_note = ?, decided_by = ? WHERE id = ?",
        (status, note or "", decided_by or "", supplier_id))
    conn.commit()
    conn.close()


# ---------- dashboard ----------

def get_stats():
    conn = _connect()

    def count(where="1=1", params=()):
        return conn.execute(f"SELECT COUNT(*) FROM suppliers WHERE {where}", params).fetchone()[0]

    stats = {
        "total": count(),
        "approved": count("status = ?", ("Approved",)),
        "pending": count("status IN (?, ?)", ("Pending", "Documents Requested")),
        "high_risk": count("risk_level = ?", ("High",)),
        "by_risk": {lvl: count("risk_level = ?", (lvl,)) for lvl in ("Low", "Medium", "High")},
    }
    conn.close()
    return stats
