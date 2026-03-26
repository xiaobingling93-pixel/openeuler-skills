#!/usr/bin/env python3
import argparse
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_get

def get_comments(repo, number):
    return api_get(f"/repos/{repo}/issues/{number}/comments", params={"per_page": 100})

def format_comment(c):
    user = c.get("user", {}).get("login", "unknown")
    date = c.get("created_at", "")[:10]
    body = c.get("body", "")
    return f"**{user}** ({date}):\n{body}\n"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue-url", required=True)
    args = parser.parse_args()

    parts = args.issue_url.replace("https://gitcode.com/", "").split("/")
    repo, _, number = f"{parts[0]}/{parts[1]}", parts[2], int(parts[3])

    comments = get_comments(repo, number)

    if not comments:
        print("No comments yet.")
    else:
        print(f"\n=== Comments on #{number} ===\n")
        for c in comments:
            print(format_comment(c))