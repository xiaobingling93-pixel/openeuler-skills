#!/usr/bin/env python3
import argparse
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_post, api_get

OE_MATE_PREFIX = "此评论来自oe-mate\n\n"

def get_current_user():
    token = get_token()
    if not token:
        return None
    resp = api_get("/user")
    return resp.get("login")

def get_comments(repo, number):
    return api_get(f"/repos/{repo}/issues/{number}/comments")

def has_commented(repo, number):
    username = get_current_user()
    if not username:
        return False
    comments = get_comments(repo, number)
    for c in comments:
        if c.get("user", {}).get("login") == username:
            return True
    return False

def post_comment(repo, number, comment):
    return api_post(f"/repos/{repo}/issues/{number}/comments", json_data={"body": comment})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue-url", required=True)
    parser.add_argument("--comment", required=True)
    args = parser.parse_args()

    parts = args.issue_url.replace("https://gitcode.com/", "").split("/")
    repo, _, number = f"{parts[0]}/{parts[1]}", parts[2], int(parts[3])

    if has_commented(repo, number):
        print(f"⚠️ Already commented on this issue, skipping.")
    else:
        full_comment = OE_MATE_PREFIX + args.comment
        result = post_comment(repo, number, full_comment)
        print(f"✅ Comment posted: {result.get('html_url', 'success')}")