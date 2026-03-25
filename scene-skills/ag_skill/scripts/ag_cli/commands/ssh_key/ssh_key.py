import click
import sys
from pathlib import Path
from ag_cli.api import new_client
from ag_cli.config import Config


@click.group()
def ssh_key():
    """Manage SSH keys"""
    pass


@ssh_key.command()
@click.argument('key_file', required=False)
@click.option('--title', '-t', required=True, help='Title for the new key')
@click.pass_obj
def add(config: Config, key_file: str, title: str):
    """Add an SSH key to your AtomGit account"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if key_file and key_file != '-':
            with open(key_file, 'r') as f:
                key_content = f.read().strip()
        else:
            key_content = sys.stdin.read().strip()
        
        data = {
            'title': title,
            'key': key_content
        }
        
        client.post('/user/keys', data)
        click.echo("SSH key added successfully")
    except Exception as e:
        raise click.ClickException(str(e))
