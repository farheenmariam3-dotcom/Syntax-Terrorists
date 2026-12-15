"""
auth.py - Team Syntax Terrorists
Two-factor authentication (OTP) with an authenticator app
(Google Authenticator, Microsoft Authenticator, Authy ...).

Login = password + a 6-digit code from the phone that changes every 30 seconds.
"""
import base64
import hashlib
import io
import os
import sqlite3

import pyotp
import qrcode

DB_FILE = "suppliers.db"
ISSUER = "Neural Grid - Syntax Terrorists"


def _app_key():
    """Secret used to create each user's OTP key. Set OTP_APP_KEY in Streamlit secrets for production."""
    try:
        import streamlit as st
        if "OTP_APP_KEY" in st.secrets:
            return str(st.secrets["OTP_APP_KEY"])
    except Exception:
        pass
    return os.environ.get("OTP_APP_KEY", "syntax-terrorists-hackathon-2026")


def otp_secret(username):
    """Each user gets their own stable OTP secret (stays the same even if the database resets)."""
    digest = hashlib.sha256(f"{_app_key()}:{username}".encode()).digest()
    return base64.b32encode(digest).decode()[:32]


def current_code(username):
    return pyotp.TOTP(otp_secret(username)).now()


def verify_code(username, code):
    code = "".join(ch for ch in str(code) if ch.isdigit())
    if len(code) != 6:
        return False
    return pyotp.TOTP(otp_secret(username)).verify(code, valid_window=1)


def qr_png(username):
    """QR code image (PNG bytes) to scan with the authenticator app."""
    uri = pyotp.TOTP(otp_secret(username)).provisioning_uri(name=username, issuer_name=ISSUER)
    img = qrcode.make(uri, box_size=8, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ---- remember who has already scanned the QR code ----

def _conn():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("CREATE TABLE IF NOT EXISTS otp_enrolled (username TEXT PRIMARY KEY)")
    return conn


def is_enrolled(username):
    conn = _conn()
    row = conn.execute("SELECT 1 FROM otp_enrolled WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row is not None


def set_enrolled(username):
    conn = _conn()
    conn.execute("INSERT OR IGNORE INTO otp_enrolled VALUES (?)", (username,))
    conn.commit()
    conn.close()
