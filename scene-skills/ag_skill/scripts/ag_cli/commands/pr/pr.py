import click
from ag_cli.api import new_client, PullRequest, Label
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


@comment.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def view(config: Config, repo: str, number: str):
    """View comments on a PR"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        comments_data = client.get(f'/repos/{owner}/{repo_name}/pulls/{number}/comments')
        
        for comment_data in comments_data:
            click.echo(f"Comment ID: {comment_data['id']}")
            click.echo(f"Author: {comment_data['user']['login']}")
            click.echo(f"Created: {comment_data['created_at']}")
            click.echo(f"Body: {comment_data['body']}")
            click.echo("-" * 40)
    except Exception as e:
        raise click.ClickException(str(e))


pr.add_command(comment)
