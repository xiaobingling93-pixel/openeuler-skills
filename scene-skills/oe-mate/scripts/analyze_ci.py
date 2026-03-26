#!/usr/bin/env python3
import argparse
import requests
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_get

BASE_URL = "https://api.gitcode.com/api/v5"

def get_job_log(org, repo, job_id):
    token = get_token()
    headers = {"Authorization": f"token {token}"}
    resp = requests.get(f"{BASE_URL}/orgs/{org}/repos/{repo}/jobs/{job_id}/trace", headers=headers, timeout=30)
    if resp.ok:
        return resp.text
    return None

def analyze_failure(org, repo, pipeline_id):
    jobs = api_get(f"/orgs/{org}/repos/{repo}/pipelines/{pipeline_id}/jobs")
    analysis = []

    for job in jobs:
        if job.get("conclusion") == "failed":
            job_id = job.get("id")
            stage = job.get("stage", "unknown")
            name = job.get("name", "unknown")
            log = get_job_log(org, repo, job_id)

            analysis.append(f"\n## Failed Job: {name} (Stage: {stage})")
            analysis.append(f"Job ID: {job_id}")

            if log:
                lines = log.split("\n")
                error_lines = [l for l in lines if "error" in l.lower() or "fail" in l.lower() or "Traceback" in l]
                if error_lines:
                    analysis.append("\n### Error Summary:")
                    analysis.extend(error_lines[:20])
                analysis.append("\n### Full Log (last 100 lines):")
                analysis.extend(lines[-100:])
            else:
                analysis.append("Could not fetch job log")

    return "\n".join(analysis) if analysis else "No failures found in pipeline"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--org", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pipeline-id", type=int, required=True)
    args = parser.parse_args()

    print(analyze_failure(args.org, args.repo, args.pipeline_id))