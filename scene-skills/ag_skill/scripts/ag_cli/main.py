import click
from ag_cli.config import new_config
from ag_cli.commands import auth, repo, pr, issue, license, ssh_key, tag


@click.group()
@click.pass_context
def cli(ctx):
    """AtomGit CLI - Work seamlessly with AtomGit from the command line."""
    try:
        config = new_config()
        ctx.obj = config
    except Exception as e:
        click.echo(f"Warning: {e}", err=True)
        ctx.obj = None


cli.add_command(auth)
cli.add_command(repo)
cli.add_command(pr)
cli.add_command(issue)
cli.add_command(license)
cli.add_command(ssh_key)
cli.add_command(tag)


if __name__ == '__main__':
    cli()
