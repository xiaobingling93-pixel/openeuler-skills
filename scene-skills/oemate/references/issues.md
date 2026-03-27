# Issue Handling Guide

## Workflow

### Step 1: List Assigned Issues

```bash
python scripts/list_issues.py --assigned --org openeuler
python scripts/list_issues.py --assigned --org src-openeuler
```

Output format:
```
[org/repo#number] Title - State - Labels
https://gitcode.com/org/repo/issues/number
```

### Step 2: Analyze Issue

For each assigned issue:
1. Read issue content
2. Understand requirements
3. Check related discussions

### Step 3: Generate Response

```bash
python scripts/generate_response.py --issue-url <url>
```

Review the generated response, modify if needed.

### Step 4: Post Comment

```bash
python scripts/post_comment.py --issue-url <url> --comment "<response>"
```

## Priority Sorting

Sort issues by:
1. P0/P1 labels (critical/high priority)
2. Creation date (older first)
3. Comment count (more discussions first)

## State Definitions

- open: Needs attention
- in_progress: Being handled
- closed: Resolved