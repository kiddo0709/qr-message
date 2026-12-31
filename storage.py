"""Saves and loads messages.

Each message is one JSON file. Files go to a Supabase bucket when SUPABASE_URL
and SUPABASE_KEY are set in the app's secrets, otherwise to the local "data"
folder. Hosts such as Streamlit Community Cloud erase local files on restart,
so use Supabase there.
"""

import base64
import json
import re
import secrets
from pathlib import Path

import requests
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"
BUCKET = "messages"
TIMEOUT = 30  # seconds


def get_secret(name: str) -> str | None:
    try:
        return st.secrets.get(name)
    except FileNotFoundError:  # no secrets file at all
        return None


def save(message: str, photos: list[bytes]) -> str:
    """Store a message and return its unguessable id."""
    message_id = secrets.token_urlsafe(16)
    body = json.dumps(
        {
            "message": message,
            "photos": [base64.b64encode(photo).decode() for photo in photos],
        }
    ).encode()

    if get_secret("SUPABASE_URL"):
        response = requests.post(
            _supabase_url(message_id),
            data=body,
            headers={**_supabase_headers(), "Content-Type": "application/json"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
    else:
        DATA_DIR.mkdir(exist_ok=True)
        (DATA_DIR / f"{message_id}.json").write_bytes(body)
    return message_id


def load(message_id: str) -> dict | None:
    """Return the stored message, or None if there is no such message."""
    # The id comes from the URL, so never let it act as a file path.
    if not re.fullmatch(r"[A-Za-z0-9_-]{22}", message_id):
        return None

    if get_secret("SUPABASE_URL"):
        response = requests.get(
            _supabase_url(message_id), headers=_supabase_headers(), timeout=TIMEOUT
        )
        # Supabase can report a missing file as status 400 with a 404 in the body.
        if response.status_code == 404 or (
            response.status_code == 400 and '"404"' in response.text
        ):
            return None
        response.raise_for_status()
        body = response.content
    else:
        path = DATA_DIR / f"{message_id}.json"
        if not path.exists():
            return None
        body = path.read_bytes()

    content = json.loads(body)
    content["photos"] = [base64.b64decode(photo) for photo in content["photos"]]
    return content


def _supabase_url(message_id: str) -> str:
    base = get_secret("SUPABASE_URL").rstrip("/")
    return f"{base}/storage/v1/object/{BUCKET}/{message_id}.json"


def _supabase_headers() -> dict:
    key = get_secret("SUPABASE_KEY")
    return {"apikey": key, "Authorization": f"Bearer {key}"}
