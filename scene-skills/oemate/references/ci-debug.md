# CI Debug Guide

## Workflow

### Step 1: List My PRs

```bash
python scripts/list_prs.py --author --org openeuler
```

### Step 2: Check CI Failures

```bash
python scripts/check_ci.py --org openeuler --repo xxx --pr-number <N>
```

### Step 3: Analyze Failure

```bash
python scripts/analyze_ci.py --job-id <id>
```

Common failure types:
- build: Compilation errors
- test: Test failures
- lint: Style violations
- security: Security issues

### Step 4: Fix and Commit

```bash
python scripts/commit_fix.py --pr-url <url> --fix "<description>"
```

## Build Failure Analysis

### Compilation Errors

1. Read error messages
2. Identify failing file/line
3. Check dependency changes
4. Fix import/module issues

### Test Failures

1. Check which tests failed
2. Read test logs
3. Determine if code change broke test or test itself is wrong
4. Fix or update test accordingly

### Timeout Issues

1. Check if build taking too long
2. Look for infinite loops
3. Check resource limits

## Push Fix

```bash
git add . && git commit -m "fix: resolve CI failure" && git push
```