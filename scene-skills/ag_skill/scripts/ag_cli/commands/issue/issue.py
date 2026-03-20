import click
from ag_cli.api import new_client, Issue
from ag_cli.config import Config


@click.group()
def issue():
    """Manage issues"""
    pass


@issue.command()
@click.argument('repo')
@click.option('--state', '-s', default='open', help='Filter by state: open, closed, all')
@click.option('--limit', '-L', default=30, help='Maximum number of issues to list')
@click.pass_obj
def list(config: Config, repo: str, state: str, limit: int):
    """List issues"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        issues_data = client.get(f'/repos/{owner}/{repo_name}/issues?state={state}')
        issues = [Issue.from_dict(i) for i in issues_data]
        
        for issue in issues:
            click.echo(f"#{issue.get_number()} {issue.title} [{issue.state}]")
    except Exception as e:
        raise click.ClickException(str(e))


@issue.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def view(config: Config, repo: str, number: str):
    """View an issue"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        issue_data = client.get(f'/repos/{owner}/{repo_name}/issues/{number}')
        issue_obj = Issue.from_dict(issue_data)
        
        click.echo(f"Title: {issue_obj.title}")
        click.echo(f"State: {issue_obj.state}")
        click.echo(f"Author: {issue_obj.user.login}")
        click.echo(f"URL: {issue_obj.html_url}")
        click.echo(f"Created: {issue_obj.created_at}")
        
        if issue_obj.body:
            click.echo(f"\n{issue_obj.body}")
    except Exception as e:
        raise click.ClickException(str(e))


@issue.command()
@click.argument('repo')
@click.option('--title', '-t', required=True, help='Issue title')
@click.option('--body', '-b', default='', help='Issue body')
@click.pass_obj
def create(config: Config, repo: str, title: str, body: str):
    """Create an issue"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        data = {
            'title': title,
            'body': body
        }
        
        issue_data = client.post(f'/repos/{owner}/{repo_name}/issues', data)
        issue_obj = Issue.from_dict(issue_data)
        
        click.echo(f"Created issue #{issue_obj.get_number()}: {issue_obj.html_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@issue.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def close(config: Config, repo: str, number: str):
    """Close an issue"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        data = {'body': '/close'}
        
        client.post(f'/repos/{owner}/{repo_name}/issues/{number}/comments', data)
        click.echo(f"Closed issue #{number}")
    except Exception as e:
        raise click.ClickException(str(e))


@click.group()
def comment():
    """Manage issue comments"""
    pass


@comment.command()
@click.argument('repo')
@click.argument('number')
@click.option('--body', required=True, help='Comment body')
@click.pass_obj
def create(config: Config, repo: str, number: str, body: str):
    """Create a comment on an issue"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        data = {'body': body}
        
        client.post(f'/repos/{owner}/{repo_name}/issues/{number}/comments', data)
        click.echo("Comment created")
    except Exception as e:
        raise click.ClickException(str(e))


@comment.command()
@click.argument('repo')
@click.argument('number')
@click.pass_obj
def view(config: Config, repo: str, number: str):
    """View comments on an issue"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        comments_data = client.get(f'/repos/{owner}/{repo_name}/issues/{number}/comments')
        
        for comment_data in comments_data:
            click.echo(f"Comment ID: {comment_data['id']}")
            click.echo(f"Author: {comment_data['user']['login']}")
            click.echo(f"Created: {comment_data['created_at']}")
            click.echo(f"Body: {comment_data['body']}")
            click.echo("-" * 40)
    except Exception as e:
        raise click.ClickException(str(e))


issue.add_command(comment)
