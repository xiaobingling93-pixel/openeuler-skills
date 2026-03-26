#!/usr/bin/env python3
import argparse
import subprocess

def commit_fix(pr_url, fix_description):
    parts = pr_url.replace("https://gitcode.com/", "").split("/")
    org, repo = parts[0], parts[1]

    print(f"Preparing fix for {org}/{repo}")
    print(f"Fix description: {fix_description}")
    print("\n=== Git Operations ===")
    print("1. Fetch latest: git fetch origin")
    print("2. Create branch: git checkout -b fix/ci-issue")
    print(f"3. Make your changes")
    print(f'4. Commit: git commit -m "fix: resolve CI failure - {fix_description}"')
    print("5. Push: git push -u origin fix/ci-issue")
    print(f"\n6. Create PR: https://gitcode.com/{org}/{repo}/compare/main...fix/ci-issue")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr-url", required=True)
    parser.add_argument("--fix", required=True, help="Description of the fix")
    args = parser.parse_args()

    commit_fix(args.pr_url, args.fix)