import click
from ag_cli.api import new_client, Repository
from ag_cli.config import Config


@click.group()
def repo():
    """Manage repositories"""
    pass


@repo.command()
@click.option('--limit', '-L', default=30, help='Maximum number of repositories to list')
@click.pass_obj
def list(config: Config, limit: int):
    """List repositories"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        repos_data = client.get('/user/repos')
        repos = [Repository.from_dict(r) for r in repos_data]
        
        for repo in repos:
            click.echo(f"{repo.owner.login}/{repo.name}")
    except Exception as e:
        raise click.ClickException(str(e))


@repo.command()
@click.argument('repo', required=False)
@click.pass_obj
def view(config: Config, repo: str):
    """View a repository"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if not repo:
            raise click.ClickException("repository required")
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        repo_data = client.get(f'/repos/{owner}/{repo_name}')
        repository = Repository.from_dict(repo_data)
        
        click.echo(f"Name: {repository.full_name}")
        click.echo(f"Description: {repository.description}")
        click.echo(f"URL: {repository.html_url}")
        click.echo(f"Stars: {repository.stars_count}")
        click.echo(f"Forks: {repository.forks_count}")
        click.echo(f"Open Issues: {repository.open_issues_count}")
        click.echo(f"Default Branch: {repository.default_branch}")
        click.echo(f"Private: {repository.private}")
    except Exception as e:
        raise click.ClickException(str(e))


@repo.command()
@click.argument('name')
@click.option('--public', is_flag=True, help='Make the repository public')
@click.option('--private', is_flag=True, help='Make the repository private')
@click.option('--description', '-d', default='', help='Repository description')
@click.pass_obj
def create(config: Config, name: str, public: bool, private: bool, description: str):
    """Create a new repository"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        data = {
            'name': name,
            'description': description,
            'private': not public if public or private else False
        }
        
        repo_data = client.post('/user/repos', data)
        repository = Repository.from_dict(repo_data)
        
        click.echo(f"Created repository: {repository.full_name}")
        click.echo(f"URL: {repository.html_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@repo.command()
@click.argument('repo')
@click.option('--branch', '-b', help='Branch to clone')
@click.pass_obj
def clone(config: Config, repo: str, branch: str):
    """Clone a repository"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        repo_data = client.get(f'/repos/{owner}/{repo_name}')
        repository = Repository.from_dict(repo_data)
        
        clone_url = repository.html_url
        if branch:
            click.echo(f"git clone -b {branch} {clone_url}")
        else:
            click.echo(f"git clone {clone_url}")
    except Exception as e:
        raise click.ClickException(str(e))


@repo.command()
@click.argument('repo')
@click.option('--yes', is_flag=True, help='Skip confirmation')
@click.pass_obj
def delete(config: Config, repo: str, yes: bool):
    """Delete a repository"""
    try:
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        if not yes:
            if not click.confirm(f"Are you sure you want to delete {repo}?"):
                click.echo("Cancelled")
                return
        
        token = config.get_token()
        client = new_client(token)
        
        client.delete(f'/repos/{owner}/{repo_name}')
        click.echo(f"Deleted repository {repo}")
    except Exception as e:
        raise click.ClickException(str(e))


@repo.command()
@click.argument('repo')
@click.option('--name', help='Name for the forked repository')
@click.option('--public', is_flag=True, help='Make the fork public')
@click.pass_obj
def fork(config: Config, repo: str, name: str, public: bool):
    """Fork a repository"""
    try:
        token = config.get_token()
        client = new_client(token)
        
        if '/' not in repo:
            raise click.ClickException(f"invalid repository format: {repo} (expected owner/repo)")
        
        owner, repo_name = repo.split('/', 1)
        
        data = {}
        if name:
            data['name'] = name
        if public:
            data['private'] = False
        
        repo_data = client.post(f'/repos/{owner}/{repo_name}/forks', data)
        repository = Repository.from_dict(repo_data)
        
        click.echo(f"Forked repository: {repository.full_name}")
        click.echo(f"URL: {repository.html_url}")
    except Exception as e:
        raise click.ClickException(str(e))
