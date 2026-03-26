#!/usr/bin/env python3
import json
import requests
from pathlib import Path

MEMORY_DIR = Path("/root/.agents/skills/oe-mate/.memory")
TOKEN_FILE = MEMORY_DIR / "credentials.json"
BASE_URL = "https://api.gitcode.com/api/v5"

def get_token():
    if TOKEN_FILE.exists():
        try:
            data = json.loads(TOKEN_FILE.read_text())
            return data.get("gitcode_token")
        except:
            pass
    return None

def api_get(endpoint, params=None):
    token = get_token()
    if not token:
        raise Exception("No token found. Run get_token.py first.")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}{endpoint}", headers=headers, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()

def api_post(endpoint, json_data=None):
    token = get_token()
    if not token:
        raise Exception("No token found. Run get_token.py first.")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{BASE_URL}{endpoint}", headers=headers, json=json_data, timeout=30)
    resp.raise_for_status()
    return resp.json()

def verify_token():
    token = get_token()
    if not token:
        return False, None
    resp = requests.get(f"{BASE_URL}/user", headers={"Authorization": f"token {token}"}, timeout=10)
    if resp.ok:
        return True, resp.json()
    return False, None

if __name__ == "__main__":
    valid, user = verify_token()
    if valid:
        print(f"Token valid! Logged in as: {user.get('login', user.get('name', 'unknown'))}")
    else:
        print("ERROR: Invalid or missing token")