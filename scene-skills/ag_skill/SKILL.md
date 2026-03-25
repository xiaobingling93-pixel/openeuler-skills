---
name: ag_cli
description: AtomGit CLI (ag) tool for managing repositories, pull requests, issues, and other Git operations on AtomGit platform. Provides commands for authentication, repository management, PR/issue handling, and more. This Python version maintains all functionality of the original Go version.
---

# AtomGit CLI (ag) Skill Guide

This skill enables interaction with AtomGit platform through the command-line interface. Use when the user needs to perform Git operations, manage repositories, handle pull requests, issues, or manage their AtomGit account. This Python version maintains all functionality of the original Go version.

## Tool Overview

| Tool | Purpose |
|------|---------|
| ag_auth | Manage authentication status and tokens |
| ag_repo | Create, view, clone, fork, and delete repositories |
| ag_pr | Manage pull requests (list, create, view, close, edit) |
| ag_issue | Manage issues (list, create, view, close, comment) |
| ag_license | Check license compliance using openEuler service |
| ag_ssh_key | Add SSH keys to AtomGit account |
| ag_tag | Manage git tags (create, list, delete) |

## Authentication Setup

Before using any commands, ensure the user has configured their authentication token:

1. **Check auth status**: `ag auth status`
2. **Token file location**: `$XDG_CONFIG_HOME/ag-cli/token.json` or `~/.config/ag-cli/token.json`
3. **Token format**:
   ```json
   {
     "access_token": "your-token-here",
     "user": "your-username"
   }
   ```

## Command Workflows

### Repository Management

**List repositories**:
```
ag repo list
```

**View repository details**:
```
ag repo view owner/repo
```

**Create a new repository**:
```
ag repo create my-project --public --description "My project"
```

**Clone a repository**:
```
ag repo clone owner/repo
```

**Fork a repository**:
```
ag repo fork owner/repo --name my-fork --public
```

**Delete a repository**:
```
ag repo delete owner/repo --yes
```

### Pull Request Operations

**List PRs**:
```
ag pr list owner/repo
ag pr list owner/repo --state closed
```

**View PR details**:
```
ag pr view owner/repo 123
```

**Create a PR**:
```
ag pr create owner/repo --title "Fix bug" --body "Description" --base master --head feature-branch
```

**Close a PR**:
```
ag pr close owner/repo 123
```

**Edit a PR**:
```
ag pr edit owner/repo 123 --title "New title" --body "New description"
```

### Issue Management

**List issues**:
```
ag issue list owner/repo
ag issue list owner/repo --state all
```

**View issue details**:
```
ag issue view owner/repo 42
```

**Create an issue**:
```
ag issue create owner/repo --title "Bug report" --body "Description"
```

**Close an issue**:
```
ag issue close owner/repo 42
```

### Comment Operations

**PR Comments**:
- Create: `ag pr comment create owner/repo 123 --body "LGTM!"`
- View: `ag pr comment view owner/repo 123`
- Edit: `ag pr comment edit owner/repo 123 456 --body "Updated comment"`
- Delete: `ag pr comment delete owner/repo 123 456`

**Issue Comments**:
- Create: `ag issue comment create owner/repo 42 --body "I can reproduce this issue"`
- View: `ag issue comment view owner/repo 42`
- Edit: `ag issue comment edit owner/repo 42 789 --body "Updated information"`
- Delete: `ag issue comment delete owner/repo 42 789`

### Tag Management

**List tags**:
```
ag tag list owner/repo
```

**Create a tag**:
```
ag tag create owner/repo v1.0.0 --message "Release version 1.0.0" --ref main
```

**Delete a tag**:
```
ag tag delete owner/repo v1.0.0
```

### SSH Key Management

**Add SSH key**:
```
ag ssh-key add ~/.ssh/id_rsa.pub --title "My Laptop"
```

### License Compliance

**Check license**:
```
ag license check MIT
ag license check Apache-2.0
```

## Error Handling

- **Authentication errors**: Verify token file exists and contains valid credentials
- **Repository not found**: Check owner/repo format (should be `owner/repo`)
- **Permission denied**: Ensure the token has appropriate scopes for the operation
- **Network errors**: Verify connectivity to AtomGit API

## Tool Call Examples

**Check authentication status**:
```
ag_auth(subcommand="status")
```

**List repositories**:
```
ag_repo(subcommand="list")
```

**View repository**:
```
ag_repo(subcommand="view", args=["owner/repo"])
```

**Create repository**:
```
ag_repo(subcommand="create", args=["my-project"], flags={"public": True, "description": "My project"})
```

**List PRs**:
```
ag_pr(subcommand="list", args=["owner/repo"], flags={"state": "open"})
```

**Create issue**:
```
ag_issue(subcommand="create", args=["owner/repo"], flags={"title": "Bug report", "body": "Description"})
```

**Check license**:
```
ag_license(subcommand="check", args=["MIT"])
```

**Add SSH key**:
```
ag_ssh_key(subcommand="add", args=["~/.ssh/id_rsa.pub"], flags={"title": "My Laptop"})
```

**Create tag**:
```
ag_tag(subcommand="create", args=["owner/repo", "v1.0.0"], flags={"message": "Release version 1.0.0", "ref": "main"})
```