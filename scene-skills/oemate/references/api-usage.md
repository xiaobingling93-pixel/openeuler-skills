# GitCode API Usage

## Base URL

```
https://api.gitcode.com/api/v5
```

## Authentication

Header: `Authorization: token <token>`

## Endpoints

### Issues

```
GET /orgs/{org}/issues?assigned={username}&state=open
GET /orgs/{org}/repos/{repo}/issues/{number}
POST /orgs/{org}/repos/{repo}/issues/{number}/comments
```

### Pull Requests

```
GET /orgs/{org}/pulls?review_requested={username}&state=open
GET /orgs/{org}/repos/{repo}/pulls/{number}
GET /orgs/{org}/repos/{repo}/pulls/{number}/commits
POST /orgs/{org}/repos/{repo}/pulls/{number}/reviews
```

### CI/CD

```
GET /orgs/{org}/repos/{repo}/pipelines?sha={commit_sha}
GET /orgs/{org}/repos/{repo}/jobs/{job_id}/trace
```

### Comments

```
GET /orgs/{org}/repos/{repo}/issues/{number}/comments
```

## Response Format

All responses are JSON. Pagination via `page` and `per_page` parameters.

## Rate Limits

- Authenticated: 5000 requests/hour
- Unauthenticated: 60 requests/hour