import click
from ag_cli.api import new_client, PullRequest, Label, Commit, ReviewComment
from ag_cli.config import Config


@click.group()
def pr():
    """Manage pull requests"""
    pass


@pr.command()
@click.argument('repo')
@click.option('--state', '-s', default='open', help='Filter by state: open, closed, all')
@click.option('--limit', '-L', default=30, help='Maximum number of PRs to list')
@click.pass_obj
def list(config: Config, repo: str, state: str, limit: int):
    """List pull requests"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        prs_data = client.get(f'/repos/{owner}/{repo_name}/pulls?state={state}')
        prs = [PullRequest.from_dict(p) for p in prs_data]

        for pr in prs:
            click.echo(f"#{pr.get_number()} {pr.title} [{pr.state}]")
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def view(config: Config, repo: str, number: str):
    """View a pull request"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        pr_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}')
        pr_obj = PullRequest.from_dict(pr_data)

        try:
            labels_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/labels')
            labels = [Label.from_dict(l) for l in labels_data]
        except:
            labels = []

        click.echo(f"Title: {pr_obj.title}")
        click.echo(f"State: {pr_obj.state}")
        click.echo(f"Author: {pr_obj.user.login}")
        click.echo(f"URL: {pr_obj.html_url}")
        click.echo(f"Branch: {pr_obj.head.ref} -> {pr_obj.base.ref}")

        if labels:
            label_names = [l.name for l in labels]
            click.echo(f"Labels: {', '.join(label_names)}")

        click.echo(f"Created: {pr_obj.created_at}")

        if pr_obj.body:
            click.echo(f"\n{pr_obj.body}")
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.argument('number')
@click.option('--color/--no-color', default=True, help='Show colored diff output')
@click.pass_obj
def diff(config: Config, repo: str, number: str, color: bool):
    """View the diff/patch of a pull request

    Use this to see file changes and line numbers for code review.
    Line numbers in @@ headers show the position for comments.
    """
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        # AtomGit API: get files list, each file has patch.diff field
        files_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/files')

        for file_info in files_data:
            filename = file_info.get('filename', '')
            patch = file_info.get('patch', {})
            diff_text = patch.get('diff', '')

            if not diff_text:
                # Binary files or no changes
                status = file_info.get('status', '')
                if status == 'deleted':
                    click.secho(f"\n=== {filename} (deleted) ===", fg='red', bold=True)
                elif status == 'added':
                    click.secho(f"\n=== {filename} (added, binary) ===", fg='green', bold=True)
                else:
                    click.secho(f"\n=== {filename} (binary/no diff) ===", dim=True)
                continue

            click.secho(f"\n=== {filename} ===", fg='yellow', bold=True)

            if color:
                for line in diff_text.split('\n'):
                    if line.startswith('@@'):
                        click.secho(line, fg='cyan', bold=True)
                    elif line.startswith('+') and not line.startswith('+++'):
                        click.secho(line, fg='green')
                    elif line.startswith('-') and not line.startswith('---'):
                        click.secho(line, fg='red')
                    else:
                        click.echo(line)
            else:
                click.echo(diff_text)
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def commits(config: Config, repo: str, number: str):
    """List commits in a pull request

    Use this to get commit SHA for creating line comments.
    """
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        commits_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/commits')
        commits_list = [Commit.from_dict(c) for c in commits_data]

        click.echo(f"Commits in PR #{number}:\n")
        for c in commits_list:
            short_sha = c.sha[:8] if c.sha else ''
            first_line = c.message.split('\n')[0] if c.message else ''
            click.echo(f"  {short_sha}  {first_line}")
            click.secho(f"           Author: {c.author_name} <{c.author_email}>", dim=True)
            click.secho(f"           Date: {c.author_date}", dim=True)
            click.echo()
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.option('--title', '-t', required=True, help='PR title')
@click.option('--body', '-b', default='', help='PR body')
@click.option('--base', default='master', help='Base branch')
@click.option('--head', required=True, help='Head branch')
@click.pass_obj
def create(config: Config, repo: str, title: str, body: str, base: str, head: str):
    """Create a pull request"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        data = {
            'title': title,
            'body': body,
            'base': base,
            'head': head
        }

        pr_data = client.post(f'/repos/{owner}/{repo_name}/pulls', data)
        pr_obj = PullRequest.from_dict(pr_data)

        html_url = pr_obj.html_url.replace('/pulls/', '/pull/')
        click.echo(f"Created PR #{pr_obj.get_number()}: {html_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.argument('number')
@click.option('--title', '-t', help='New PR title')
@click.option('--body', '-b', help='New PR body')
@click.pass_obj
def edit(config: Config, repo: str, number: str, title: str, body: str):
    """Edit a pull request"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        data = {}
        if title:
            data['title'] = title
        if body:
            data['body'] = body

        if not data:
            raise click.ClickException("at least one of --title or --body must be provided")

        pr_data = client.patch(f'/repos/{owner}/{repo_name}/pulls/{number}', data)
        pr_obj = PullRequest.from_dict(pr_data)

        click.echo(f"Updated PR #{pr_obj.get_number()}: {pr_obj.html_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@pr.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def close(config: Config, repo: str, number: str):
    """Close a pull request"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        data = {'state': 'closed'}

        pr_data = client.patch(f'/repos/{owner}/{repo_name}/pulls/{number}', data)
        pr_obj = PullRequest.from_dict(pr_data)

        click.echo(f"Closed PR #{pr_obj.get_number()}: {pr_obj.html_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@click.group()
def comment():
    """Manage PR comments"""
    pass


@comment.command()
@click.argument('repo')
@click.argument('number')
@click.option('--body', required=True, help='Comment body')
@click.pass_obj
def create(config: Config, repo: str, number: str, body: str):
    """Create a comment on a PR"""
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        data = {'body': body}

        client.post(f'/repos/{owner}/{repo_name}/pulls/{number}/comments', data)
        click.echo("Comment created")
    except Exception as e:
        raise click.ClickException(str(e))


@comment.command('create-line')
@click.argument('repo')
@click.argument('number')
@click.option('--body', required=True, help='Comment body')
@click.option('--path', required=True, help='File path in the repository')
@click.option('--line', required=True, type=int, help='Line number in the file (from diff @@ header)')
@click.option('--commit-id', default=None, help='Commit SHA (uses latest commit if not specified)')
@click.option('--side', type=click.Choice(['LEFT', 'RIGHT']), default='RIGHT', help='Side of diff (LEFT=base, RIGHT=head)')
@click.pass_obj
def create_line(config: Config, repo: str, number: str, body: str, path: str, line: int, commit_id: str, side: str):
    """Create a review comment on a specific line of a file in a PR.

    \b
    Usage workflow:
    1. Run 'ag pr diff owner/repo 123' to see the patch
    2. Find the file path and line number from @@ headers
    3. Run this command with the path and line number

    \b
    Example:
      ag pr comment create-line owner/repo 123 \\
        --path "src/main.py" \\
        --line 42 \\
        --body "Consider using a more descriptive variable name"

    Note: Line numbers refer to positions in the diff, shown in @@ headers.
    For added lines (+prefix), use the line number in the new file.
    For removed lines (-prefix), use --side LEFT and the line number in the old file.
    """
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        # Auto-fetch latest commit if not provided
        if not commit_id:
            commits_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/commits')
            if commits_data:
                commit_id = commits_data[-1].get('sha', '')
                click.secho(f"Using latest commit: {commit_id[:8]}", dim=True)

        data = {
            'body': body,
            'path': path,
            'line': line,
            'side': side
        }

        if commit_id:
            data['commit_id'] = commit_id

        result = client.post(f'/repos/{owner}/{repo_name}/pulls/{number}/comments', data)
        click.secho(f"✓ Review comment created on {path}:{line}", fg='green')
        if result.get('html_url'):
            click.echo(f"  URL: {result.get('html_url')}")
    except Exception as e:
        raise click.ClickException(str(e))


@comment.command()
@click.argument('repo')
@click.argument('number')
@click.option('--show-line-info/--no-line-info', default=True, help='Show file path and line number for review comments')
@click.pass_obj
def view(config: Config, repo: str, number: str, show_line_info: bool):
    """View comments on a PR

    Shows both regular comments and review comments (with file/line info).
    """
    try:
        token = config.get_token()
        client = new_client(token)

        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")

        owner, repo_name = repo.split('/', 1)

        # Get review comments (line-specific)
        review_comments_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/comments')
        review_comments = [ReviewComment.from_dict(c) for c in review_comments_data]

        # Get issue comments (general)
        try:
            issue_comments_data = client.get(f'/repos/{owner}/{repo_name}/issues/{number}/comments')
        except:
            issue_comments_data = []

        # Display review comments
        if review_comments:
            click.secho("\n=== Review Comments (Line-specific) ===", bold=True)
            for rc in review_comments:
                click.echo()
                if show_line_info and rc.path:
                    click.secho(f"📄 {rc.path}:{rc.line}", fg='cyan', bold=True)
                click.echo(f"  ID: {rc.id}")
                click.echo(f"  Author: {rc.user.login}")
                click.echo(f"  Created: {rc.created_at}")
                if rc.commit_id:
                    click.secho(f"  Commit: {rc.commit_id[:8]}", dim=True)
                click.echo(f"  Body:")
                for line in rc.body.split('\n'):
                    click.echo(f"    {line}")

        # Display general comments
        if issue_comments_data:
            click.secho("\n=== General Comments ===", bold=True)
            for c in issue_comments_data:
                click.echo()
                click.echo(f"  ID: {c.get('id')}")
                click.echo(f"  Author: {c.get('user', {}).get('login', 'unknown')}")
                click.echo(f"  Created: {c.get('created_at')}")
                click.echo(f"  Body:")
                for line in c.get('body', '').split('\n'):
                    click.echo(f"    {line}")

        if not review_comments and not issue_comments_data:
            click.echo("No comments found on this PR.")

    except Exception as e:
        raise click.ClickException(str(e))


pr.add_command(comment)
