#!/usr/bin/env python3
import argparse
import sys
import requests
from pathlib import Path

MEMORY_DIR = Path("/root/.agents/skills/oe-mate/.memory")
TOKEN_FILE = MEMORY_DIR / "credentials.json"

def load_token():
    if TOKEN_FILE.exists():
        import json
        data = json.loads(TOKEN_FILE.read_text())
        return data.get("gitcode_token")
    return None

def get_assigned_issues(state="open"):
    token = load_token()
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get("https://api.gitcode.com/api/v5/user/issues", headers=headers, params={"state": state, "per_page": 100}, timeout=30)
    resp.raise_for_status()
    return resp.json()

def get_created_issues(state="open"):
    token = load_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    repos_to_check = [
        "openeuler/openEuler-agreements",
        "openeuler/docs-centralized",
        "openeuler/open-source-summer",
    ]
    
    all_issues = []
    for repo in repos_to_check:
        page = 1
        while True:
            resp = requests.get(f"https://api.gitcode.com/api/v5/repos/{repo}/issues", headers=headers, params={"state": state, "per_page": 100, "page": page}, timeout=30)
            if not resp.ok:
                break
            issues = resp.json()
            if not issues:
                break
            my_issues = [i for i in issues if i.get("user", {}).get("login") == "duan_pengjie"]
            all_issues.extend(my_issues)
            if len(issues) < 100:
                break
            page += 1
    
    return all_issues

def format_issue(issue):
    repo = issue.get("repository", {}).get("full_name", "")
    number = issue.get("number")
    title = issue.get("title", "")
    state = issue.get("state", "")
    labels = [l.get("name") for l in issue.get("labels", [])]
    url = issue.get("html_url", "")
    return f"[{repo}#{number}] {title} - {state} - {', '.join(labels)}\n{url}"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--org", help="Filter by organization (openeuler or src-openeuler)")
    parser.add_argument("--assigned", action="store_true", help="Show issues assigned to me (default)")
    parser.add_argument("--created", action="store_true", help="Show issues created by me")
    parser.add_argument("--state", default="open", help="Issue state: open, closed, or all")
    args = parser.parse_args()

    if args.created:
        issues = get_created_issues(state=args.state)
    else:
        issues = get_assigned_issues(state=args.state)

    if args.org:
        issues = [i for i in issues if args.org in i.get("repository", {}).get("full_name", "")]

    if not issues:
        print("No issues found")
    else:
        print(f"\n=== Issues ({len(issues)}) ===\n")
        for issue in issues:
            print(format_issue(issue))