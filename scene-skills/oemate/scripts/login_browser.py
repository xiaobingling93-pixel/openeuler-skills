#!/usr/bin/env python3
import os
import re
import time
from playwright.sync_api import sync_playwright

BASE_URL = "https://gitcode.com"
API_BASE = "https://api.gitcode.com/api/v5"

def extract_token_from_page(page):
    token = None
    try:
        local_storage = page.evaluate("() => localStorage.getItem('access_token')")
        if local_storage:
            token = local_storage
    except:
        pass

    if not token:
        try:
            token = page.evaluate("() => JSON.parse(localStorage.getItem('user')).access_token")
        except:
            pass

    if not token:
        try:
            cookies = page.context.cookies()
            for c in cookies:
                if c['name'] == '_token':
                    token = c['value']
                    break
        except:
            pass

    return token

def login_via_browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print("Opening GitCode login page...")
        page.goto(f"{BASE_URL}/user/sign_in")

        print("Please login manually in the browser.")
        print("Wait for login to complete...")

        page.wait_for_url(lambda url: "gitcode.com" in url and "/user/sign_in" not in url, timeout=300000)

        time.sleep(2)

        token = extract_token_from_page(page)

        if token:
            print(f"\nToken extracted successfully!")
            print(f"Token: {token}")
            browser.close()
            return token
        else:
            print("\nCould not extract token from page")
            print("Please try again or use manual token method")
            browser.close()
            return None

if __name__ == "__main__":
    token = login_via_browser()
    if token:
        print("\n" + "="*50)
        print("Add this to your shell profile:")
        print(f'export GITCODE_TOKEN="{token}"')
        print("="*50)