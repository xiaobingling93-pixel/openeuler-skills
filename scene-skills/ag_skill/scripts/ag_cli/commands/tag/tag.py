import click
from ag_cli.api import new_client, Tag
from ag_cli.config import Config


@click.group()
def tag():
    """Manage tags"""
    pass


@tag.command()
@click.argument('repo')
@click.pass_obj
def list(config: Config, repo: str):
    """List tags"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        tags_data = client.get(f'/repos/{owner}/{repo_name}/tags')
        tags = [Tag.from_dict(t) for t in tags_data]
        
        if not tags:
            click.echo("No tags found")
            return
        
        for tag in tags:
            click.echo(tag.name)
    except Exception as e:
        raise click.ClickException(str(e))


@tag.command()
@click.argument('repo')
@click.argument('tag_name')
@click.option('--message', '-m', default='', help='Tag message')
@click.option('--ref', default='', help='The SHA value or branch name to create the tag from')
@click.pass_obj
def create(config: Config, repo: str, tag_name: str, message: str, ref: str):
    """Create a tag"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        data = {
            'tag_name': tag_name,
            'message': message,
            'refs': ref
        }
        
        tag_data = client.post(f'/repos/{owner}/{repo_name}/tags', data)
        tag_obj = Tag.from_dict(tag_data)
        
        click.echo(f"Created tag {tag_obj.name}")
    except Exception as e:
        raise click.ClickException(str(e))


@tag.command()
@click.argument('repo')
@click.argument('tag_name')
@click.pass_obj
def delete(config: Config, repo: str, tag_name: str):
    """Delete a tag"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        client.delete(f'/repos/{owner}/{repo_name}/tags/{tag_name}')
        click.echo(f"Deleted tag {tag_name}")
    except Exception as e:
        raise click.ClickException(str(e))
