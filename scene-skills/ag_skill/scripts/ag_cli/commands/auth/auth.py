import click
from ag_cli.config import Config


@click.group()
def auth():
    """Authenticate with AtomGit"""
    pass


@auth.command()
@click.pass_obj
def status(config: Config):
    """View authentication status"""
    try:
        token = config.get_token()
        user = config.get_user()
        
        masked_token = token
        if len(token) > 8:
            masked_token = token[:4] + "****" + token[-4:]
        
        click.echo(f"✓ Logged in to atomgit.com as {user}")
        click.echo(f"  Token: {masked_token}")
    except Exception as e:
        click.echo("✗ Not authenticated")
        click.echo(f"  Token file error: {e}")


@auth.command()
@click.pass_obj
def token(config: Config):
    """Print the authentication token"""
    try:
        token = config.get_token()
        click.echo(token)
    except Exception as e:
        raise click.ClickException(f"not authenticated: {e}")
