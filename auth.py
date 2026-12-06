"""Accounts, sign-in and saved chats for the College Assistant.

- Sign-in is handled by Firebase Authentication (email + password, and Google).
  The web app config is read from .env (FIREBASE_API_KEY, FIREBASE_AUTH_DOMAIN,
  FIREBASE_PROJECT_ID, FIREBASE_APP_ID, ...). Passwords are checked by Firebase
  and are not stored by this app.
- A local SQLite file (data/app.db) keeps each user's profile row and their
  saved chats. Accounts made before Firebase was added still carry a salted
  PBKDF2 hash there; it is used once to move the account to Firebase at the
  next log in, then erased.
"""

import hashlib
import hmac
import json
import os
import re
import sqlite3
import time
import uuid

import requests
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "app.db")
PBKDF2_ROUNDS = 240_000
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

load_dotenv(os.path.join(BASE_DIR, ".env"))
os.makedirs(DATA_DIR, exist_ok=True)


def _db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


with _db() as _c:
    _c.executescript(
        """
        CREATE TABLE IF NOT EXISTS users(
            id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
            pw_hash TEXT, salt TEXT, provider TEXT NOT NULL, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS chats(
            id TEXT PRIMARY KEY, user_id TEXT NOT NULL, title TEXT NOT NULL,
            messages TEXT NOT NULL, updated REAL NOT NULL);
        """
    )


# ------------------------------------------------------------------ accounts
def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), PBKDF2_ROUNDS).hex()


def _public(row):
    return {"id": row["id"], "email": row["email"], "name": row["name"], "provider": row["provider"]}


def _row(email: str):
    with _db() as c:
        return c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()


def get_user(email: str):
    row = _row(email.strip().lower())
    return _public(row) if row else None


def upsert_user(email: str, name: str, provider: str):
    """Returns the local profile for a signed-in email, creating it on first sign-in."""
    email = email.strip().lower()
    with _db() as c:
        c.execute("INSERT OR IGNORE INTO users VALUES(?,?,?,?,?,?,?)",
                  (uuid.uuid4().hex, email, name or email.split("@")[0], None, None, provider, time.time()))
    return get_user(email)


# ------------------------------------------------------------ Firebase auth
FIREBASE_CONFIG = {
    "apiKey": os.getenv("FIREBASE_API_KEY", "").strip(),
    "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN", "").strip(),
    "projectId": os.getenv("FIREBASE_PROJECT_ID", "").strip(),
    "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET", "").strip(),
    "messagingSenderId": os.getenv("FIREBASE_MESSAGING_SENDER_ID", "").strip(),
    "appId": os.getenv("FIREBASE_APP_ID", "").strip(),
    "measurementId": os.getenv("FIREBASE_MEASUREMENT_ID", "").strip(),
}
_IDENTITY_URL = "https://identitytoolkit.googleapis.com/v1/accounts:"
_BAD_LOGIN = ("INVALID_LOGIN_CREDENTIALS", "EMAIL_NOT_FOUND", "INVALID_PASSWORD")
_MESSAGES = {
    "EMAIL_EXISTS": "An account with this email already exists. Log in instead.",
    "INVALID_EMAIL": "That email address does not look right.",
    "WEAK_PASSWORD": "Use a password of at least 8 characters.",
    "USER_DISABLED": "This account has been disabled.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Please wait a few minutes and try again.",
    "OPERATION_NOT_ALLOWED": "This sign-in method is switched off in the Firebase console.",
}


class FirebaseError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code

    def for_user(self) -> ValueError:
        if self.code in _BAD_LOGIN:
            return ValueError("Wrong email or password.")
        return ValueError(_MESSAGES.get(self.code, f"Sign-in failed ({self.code})."))


def firebase_enabled() -> bool:
    return bool(FIREBASE_CONFIG["apiKey"] and FIREBASE_CONFIG["authDomain"])


def _firebase(action: str, **payload):
    """Calls the Firebase Auth REST API. Raises FirebaseError with Firebase's error code."""
    if not FIREBASE_CONFIG["apiKey"]:
        raise ValueError("Firebase is not set up. Add the FIREBASE_* values to the .env file and restart.")
    try:
        data = requests.post(_IDENTITY_URL + action, params={"key": FIREBASE_CONFIG["apiKey"]},
                             json=payload, timeout=15).json()
    except (requests.RequestException, ValueError):
        raise ValueError("Could not reach the sign-in service. Check your internet connection and try again.")
    if "error" in data:
        raise FirebaseError(str(data["error"].get("message", "UNKNOWN")).split(" : ")[0].strip())
    return data


def _register(email: str, password: str, name: str):
    account = _firebase("signUp", email=email, password=password, returnSecureToken=True)
    try:
        _firebase("update", idToken=account["idToken"], displayName=name)
    except (FirebaseError, ValueError):
        pass  # the name is also kept locally
    return account


def create_user(name: str, email: str, password: str):
    """Returns the new user. Raises ValueError with a message meant for the user."""
    name, email = name.strip(), email.strip().lower()
    if not name:
        raise ValueError("Please enter your name.")
    if not EMAIL_RE.match(email):
        raise ValueError("That email address does not look right.")
    if len(password) < 8:
        raise ValueError("Use a password of at least 8 characters.")
    if _row(email):
        raise ValueError("An account with this email already exists. Log in instead.")
    try:
        _register(email, password, name)
    except FirebaseError as e:
        raise e.for_user()
    return upsert_user(email, name, "email")


def verify_user(email: str, password: str):
    """Returns the user for a correct email + password. Raises ValueError otherwise."""
    email = email.strip().lower()
    if not email or not password:
        raise ValueError("Enter your email and password.")
    row = _row(email)
    legacy = bool(row and row["pw_hash"])  # account made before Firebase, not moved over yet
    legacy_ok = legacy and hmac.compare_digest(_hash(password, row["salt"]), row["pw_hash"])
    try:
        account = _firebase("signInWithPassword", email=email, password=password, returnSecureToken=True)
    except FirebaseError as e:
        if e.code in _BAD_LOGIN and legacy_ok:
            try:  # right password for an old local account: create it in Firebase with the same password
                account = _register(email, password, row["name"])
            except FirebaseError:
                raise ValueError("Wrong email or password.")
        elif e.code in _BAD_LOGIN and row and row["provider"] == "google" and not legacy:
            raise ValueError("This account was created with Google. Use that button to sign in.")
        else:
            raise e.for_user()
    if legacy and not legacy_ok:
        raise ValueError("Wrong email or password.")
    if legacy:
        with _db() as c:
            c.execute("UPDATE users SET pw_hash=NULL, salt=NULL WHERE email=?", (email,))
    return upsert_user(email, account.get("displayName", ""), "email")


def verify_google_token(id_token: str):
    """Returns the user for a Firebase ID token produced by the Google sign-in popup."""
    try:
        found = _firebase("lookup", idToken=id_token).get("users") or [{}]
    except FirebaseError:
        raise ValueError("Google sign-in could not be verified. Please try again.")
    info = found[0]
    if not info.get("email") or not info.get("emailVerified"):
        raise ValueError("Google did not share a verified email address.")
    return upsert_user(info["email"], info.get("displayName", ""), "google")


# --------------------------------------------------------------------- chats
def list_chats(user_id: str, limit: int = 20):
    with _db() as c:
        rows = c.execute("SELECT id, title FROM chats WHERE user_id=? ORDER BY updated DESC LIMIT ?",
                         (user_id, limit)).fetchall()
    return [dict(r) for r in rows]


def load_chat(user_id: str, chat_id: str):
    with _db() as c:
        row = c.execute("SELECT * FROM chats WHERE id=? AND user_id=?", (chat_id, user_id)).fetchone()
    return {"id": row["id"], "title": row["title"], "messages": json.loads(row["messages"])} if row else None


def save_chat(user_id: str, chat: dict):
    with _db() as c:
        c.execute("INSERT OR REPLACE INTO chats VALUES(?,?,?,?,?)",
                  (chat["id"], user_id, chat["title"], json.dumps(chat["messages"]), time.time()))


def delete_chat(user_id: str, chat_id: str):
    with _db() as c:
        c.execute("DELETE FROM chats WHERE id=? AND user_id=?", (chat_id, user_id))


def count_answers(user_id: str) -> int:
    with _db() as c:
        rows = c.execute("SELECT messages FROM chats WHERE user_id=?", (user_id,)).fetchall()
    return sum(1 for r in rows for m in json.loads(r["messages"])
               if m["role"] == "assistant" and not m.get("error"))
