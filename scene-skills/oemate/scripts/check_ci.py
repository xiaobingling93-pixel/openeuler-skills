#!/usr/bin/env python3
import argparse
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_get

def check_ci(org, repo, pr_number):
    pr = api_get(f"/orgs/{org}/repos/{repo}/pulls/{pr_number}")
    head_sha = pr.get("head", {}).get("sha", "")

    pipelines = api_get(f"/orgs/{org}/repos/{repo}/pipelines", params={"sha": head_sha, "per_page": 3})

    status = pr.get("status", "unknown")
    conclusion = pr.get("conclusion", "unknown")
    print(f"PR #{pr_number} CI Status:")
    print(f"  Status: {status}")
    print(f"  Conclusion: {conclusion}")

    if pipelines and isinstance(pipelines, list):
        for p in pipelines[:3]:
            print(f"  Pipeline #{p.get('id')}: {p.get('status')} - {p.get('conclusion')}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--org", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr-number", type=int, required=True)
    args = parser.parse_args()

    check_ci(args.org, args.repo, args.pr_number)