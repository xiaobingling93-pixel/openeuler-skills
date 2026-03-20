from dataclasses import dataclass, field
from typing import List, Optional, Any


@dataclass
class User:
    id: str = ""
    login: str = ""
    name: str = ""
    email: str = ""
    html_url: str = ""
    type: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        return cls(
            id=data.get('id', ''),
            login=data.get('login', ''),
            name=data.get('name', ''),
            email=data.get('email', ''),
            html_url=data.get('html_url', ''),
            type=data.get('type', '')
        )


@dataclass
class Repository:
    id: int = 0
    name: str = ""
    full_name: str = ""
    description: str = ""
    html_url: str = ""
    private: bool = False
    default_branch: str = ""
    stars_count: int = 0
    forks_count: int = 0
    open_issues_count: int = 0
    owner: User = field(default_factory=User)

    @classmethod
    def from_dict(cls, data: dict) -> 'Repository':
        owner_data = data.get('owner', {})
        return cls(
            id=data.get('id', 0),
            name=data.get('name', ''),
            full_name=data.get('full_name', ''),
            description=data.get('description', ''),
            html_url=data.get('html_url', ''),
            private=data.get('private', False),
            default_branch=data.get('default_branch', ''),
            stars_count=data.get('stars_count', 0),
            forks_count=data.get('forks_count', 0),
            open_issues_count=data.get('open_issues_count', 0),
            owner=User.from_dict(owner_data) if owner_data else User()
        )


@dataclass
class Branch:
    ref: str = ""
    sha: str = ""
    repo: Optional[Repository] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'Branch':
        repo_data = data.get('repo')
        return cls(
            ref=data.get('ref', ''),
            sha=data.get('sha', ''),
            repo=Repository.from_dict(repo_data) if repo_data else None
        )


@dataclass
class Label:
    id: int = 0
    name: str = ""
    description: str = ""
    color: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> 'Label':
        return cls(
            id=data.get('id', 0),
            name=data.get('name', ''),
            description=data.get('description', ''),
            color=data.get('color', '')
        )


@dataclass
class PullRequest:
    id: int = 0
    number: Any = ""
    title: str = ""
    body: str = ""
    state: str = ""
    html_url: str = ""
    user: User = field(default_factory=User)
    head: Branch = field(default_factory=Branch)
    base: Branch = field(default_factory=Branch)
    labels: List[Label] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""
    merged: bool = False
    mergeable: bool = False

    def get_number(self) -> str:
        if isinstance(self.number, str):
            return self.number
        elif isinstance(self.number, (int, float)):
            return str(int(self.number))
        return str(self.number)

    @classmethod
    def from_dict(cls, data: dict) -> 'PullRequest':
        return cls(
            id=data.get('id', 0),
            number=data.get('number', ''),
            title=data.get('title', ''),
            body=data.get('body', ''),
            state=data.get('state', ''),
            html_url=data.get('html_url', ''),
            user=User.from_dict(data.get('user', {})),
            head=Branch.from_dict(data.get('head', {})),
            base=Branch.from_dict(data.get('base', {})),
            labels=[Label.from_dict(l) for l in data.get('labels', [])],
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', ''),
            merged=data.get('merged', False),
            mergeable=data.get('mergeable', False)
        )


@dataclass
class Issue:
    id: int = 0
    number: Any = ""
    title: str = ""
    body: str = ""
    state: str = ""
    html_url: str = ""
    user: User = field(default_factory=User)
    labels: List[Label] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def get_number(self) -> str:
        if isinstance(self.number, str):
            return self.number
        elif isinstance(self.number, (int, float)):
            return str(int(self.number))
        return str(self.number)

    @classmethod
    def from_dict(cls, data: dict) -> 'Issue':
        return cls(
            id=data.get('id', 0),
            number=data.get('number', ''),
            title=data.get('title', ''),
            body=data.get('body', ''),
            state=data.get('state', ''),
            html_url=data.get('html_url', ''),
            user=User.from_dict(data.get('user', {})),
            labels=[Label.from_dict(l) for l in data.get('labels', [])],
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', '')
        )


@dataclass
class Comment:
    id: int = 0
    body: str = ""
    user: User = field(default_factory=User)
    created_at: str = ""
    updated_at: str = ""
    html_url: str = ""
    parent_id: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'Comment':
        return cls(
            id=data.get('id', 0),
            body=data.get('body', ''),
            user=User.from_dict(data.get('user', {})),
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', ''),
            html_url=data.get('html_url', ''),
            parent_id=data.get('parent_id')
        )


@dataclass
class Tag:
    name: str = ""
    message: str = ""
    commit_sha: str = ""
    commit_url: str = ""
    tagger_name: str = ""
    tagger_email: str = ""
    tagger_date: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> 'Tag':
        commit = data.get('commit', {})
        tagger = data.get('tagger', {})
        return cls(
            name=data.get('name', ''),
            message=data.get('message', ''),
            commit_sha=commit.get('sha', ''),
            commit_url=commit.get('url', ''),
            tagger_name=tagger.get('name', ''),
            tagger_email=tagger.get('email', ''),
            tagger_date=tagger.get('date', '')
        )
