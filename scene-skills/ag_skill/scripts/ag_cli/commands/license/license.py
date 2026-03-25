import click
import requests
from ag_cli.config import Config


@click.group()
def license():
    """License compliance checking"""
    pass


@license.command()
@click.argument('license_name')
@click.pass_obj
def check(config: Config, license_name: str):
    """Check license compliance"""
    try:
        url = f"https://compliance.openeuler.org/check?license={license_name}"
        response = requests.get(url)
        
        if response.status_code == 200:
            if response.text:
                click.echo(response.text)
            else:
                click.echo("未知")
        else:
            click.echo(f"Error: {response.status_code}")
    except Exception as e:
        raise click.ClickException(str(e))
