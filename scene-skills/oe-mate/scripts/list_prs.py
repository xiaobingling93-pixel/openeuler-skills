#!/usr/bin/env python3
import argparse
import requests
from pathlib import Path

MEMORY_DIR = Path("/root/.agents/skills/oe-mate/.memory")
TOKEN_FILE = MEMORY_DIR / "credentials.json"
QUICK_ISSUE_API = "https://quickissue.openeuler.org"

def load_token():
    if TOKEN_FILE.exists():
        import json
        data = json.loads(TOKEN_FILE.read_text())
        return data.get("gitcode_token")
    return None

def get_prs_from_quickissue(params):
    token = load_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    all_prs = []
    page = 1
    
    while True:
        resp = requests.get(f"{QUICK_ISSUE_API}/api-issues/pulls", headers=headers, params={**params, "page": page, "per_page": 50}, timeout=30)
        if not resp.ok:
            break
        data = resp.json()
        prs = data.get("data", [])
        if not prs:
            break
        all_prs.extend(prs)
        total_pages = data.get("page", 1)
        if page >= total_pages:
            break
        page += 1
    
    return all_prs

def list_prs_author(state="open"):
    if state == "all":
        open_prs = get_prs_from_quickissue({"state": "open", "author": "duan_pengjie"})
        closed_prs = get_prs_from_quickissue({"state": "closed", "author": "duan_pengjie"})
        return open_prs + closed_prs
    return get_prs_from_quickissue({"state": state, "author": "duan_pengjie"})

def list_prs_for_review(state="open"):
    if state == "all":
        open_prs = get_prs_from_quickissue({"state": "open", "assignee": "duan_pengjie"})
        closed_prs = get_prs_from_quickissue({"state": "closed", "assignee": "duan_pengjie"})
        return open_prs + closed_prs
    return get_prs_from_quickissue({"state": state, "assignee": "duan_pengjie"})

def format_pr(pr):
    link = pr.get("link", "")
    number = link.split("/")[-1] if link else pr.get("number", "?")
    repo = f"{pr.get('org')}/{pr.get('repo')}"
    title = pr.get("title", "")
    state = pr.get("state", "")
    return f"[{repo}#{number}] {title} - {state}\n{link}"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--org", help="Filter by organization (openeuler or src-openeuler)")
    parser.add_argument("--author", action="store_true", help="Show PRs created by me")
    parser.add_argument("--review-requested", action="store_true", help="Show PRs pending my review")
    parser.add_argument("--state", default="open", help="PR state: open, closed, or all")
    args = parser.parse_args()

    if args.author:
        prs = list_prs_author(state=args.state)
    elif args.review_requested:
        prs = list_prs_for_review(state=args.state)
    else:
        print("Error: Must specify --author or --review-requested")
        exit(1)

    if args.org:
        prs = [p for p in prs if p.get("org") == args.org]

    if not prs:
        print("No PRs found")
    else:
        print(f"\n=== PRs ({len(prs)}) ===\n")
        for pr in prs:
            print(format_pr(pr))