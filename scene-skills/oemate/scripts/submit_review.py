#!/usr/bin/env python3
import argparse
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_post

def submit_review(repo, number, event, comment=""):
    return api_post(f"/repos/{repo}/pulls/{number}/reviews", json_data={"event": event.upper(), "body": comment})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr-url", required=True)
    parser.add_argument("--approval", required=True, choices=["approved", "changes_requested", "comment"])
    parser.add_argument("--comment", default="")
    args = parser.parse_args()

    # Support both gitcode.com and atomgit.com
    url = args.pr_url.replace("https://atomgit.com/", "https://gitcode.com/")
    parts = url.replace("https://gitcode.com/", "").split("/")
    repo = f"{parts[0]}/{parts[1]}"
    _, number = parts[2], int(parts[3])

    submit_review(repo, number, args.approval, args.comment)
    print(f"Review submitted: {args.approval}")