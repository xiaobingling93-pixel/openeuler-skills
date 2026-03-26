#!/usr/bin/env python3
import os
import json
import requests
from pathlib import Path

MEMORY_DIR = Path("/root/.agents/skills/oe-mate/.memory")
TOKEN_FILE = MEMORY_DIR / "credentials.json"
BASE_URL = "https://api.gitcode.com/api/v5"

def load_token():
    if TOKEN_FILE.exists():
        try:
            data = json.loads(TOKEN_FILE.read_text())
            return data.get("gitcode_token")
        except:
            pass
    return None

def save_token(token):
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(json.dumps({"gitcode_token": token}))

def verify_token(token):
    resp = requests.get(f"{BASE_URL}/user", headers={"Authorization": f"Bearer {token}"}, timeout=10)
    if resp.ok:
        return True, resp.json()
    return False, None

def main():
    token = load_token()

    if token:
        valid, user = verify_token(token)
        if valid:
            username = user.get('login', user.get('name', 'unknown'))
            print(f"Using cached token for: {username}")
            return
        else:
            print("Cached token expired, please provide new token")

    print("Please create a token at: https://gitcode.com/setting/token-classic")
    print()
    new_token = input("Enter your GitCode token: ").strip()

    if not new_token:
        print("No token provided")
        return

    valid, user = verify_token(new_token)
    if valid:
        save_token(new_token)
        username = user.get('login', user.get('name', 'unknown'))
        print(f"Token saved! Logged in as: {username}")
    else:
        print("Invalid token. Please create one at https://gitcode.com/setting/token-classic")

if __name__ == "__main__":
    main()