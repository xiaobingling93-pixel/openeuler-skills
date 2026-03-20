import json
import os
from pathlib import Path
from typing import Optional, Tuple


DEFAULT_HOST = "atomgit.com"
CONFIG_FILE = "config.json"
APP_NAME = "ag-cli"
TOKEN_FILE = "token.json"
LEGACY_TOKEN_FILE = ".atomgit_personal_token.json"


class Config:
    def __init__(self):
        self.host = DEFAULT_HOST
        self._token: Optional[str] = None
        self._user: Optional[str] = None
        self._load_token_from_file()

    def _load_token_from_file(self) -> None:
        paths = self._get_token_file_paths()
        
        if not paths:
            raise Exception("no token file paths available, please make sure user $HOME or $XDG_CONFIG_HOME is set")
        
        failed_paths = []
        for path in paths:
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
                    self._token = data.get('access_token')
                    self._user = data.get('user')
                    return
            except (FileNotFoundError, json.JSONDecodeError) as e:
                failed_paths.append(path)
                continue
        
        raise Exception(f"token file not found.\nSearched locations:\n  - " + "\n  - ".join(failed_paths))

    def _get_token_file_paths(self) -> list:
        paths = []
        
        xdg_config_home = os.environ.get('XDG_CONFIG_HOME')
        home_dir = Path.home()
        
        if xdg_config_home:
            paths.append(Path(xdg_config_home) / APP_NAME / TOKEN_FILE)
        
        if not xdg_config_home:
            paths.append(home_dir / ".config" / APP_NAME / TOKEN_FILE)
        
        paths.append(home_dir / LEGACY_TOKEN_FILE)
        
        return [str(p) for p in paths]

    def get_token(self) -> str:
        if self._token:
            return self._token
        
        self._load_token_from_file()
        return self._token

    def get_user(self) -> str:
        if self._user:
            return self._user
        
        self._load_token_from_file()
        return self._user

    def get_host(self) -> str:
        return self.host


def new_config() -> Config:
    return Config()
