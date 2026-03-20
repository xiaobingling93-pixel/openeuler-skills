import requests
import json
from typing import Any, Dict, Optional


BASE_URL = "https://api.atomgit.com"
API_VERSION = "/api/v5"


class Client:
    def __init__(self, token: str):
        self.base_url = BASE_URL + API_VERSION
        self.token = token
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })

    def _request(self, method: str, path: str, data: Optional[Dict] = None) -> Any:
        url = self.base_url + path
        
        if method == 'GET':
            response = self.session.get(url)
        elif method == 'POST':
            response = self.session.post(url, json=data)
        elif method == 'PUT':
            response = self.session.put(url, json=data)
        elif method == 'PATCH':
            response = self.session.patch(url, json=data)
        elif method == 'DELETE':
            response = self.session.delete(url)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        if response.status_code not in [200, 201]:
            raise Exception(f"API error: {response.status_code} - {response.text}")
        
        if response.text:
            return response.json()
        return None

    def get(self, path: str) -> Any:
        return self._request('GET', path)

    def post(self, path: str, data: Optional[Dict] = None) -> Any:
        return self._request('POST', path, data)

    def put(self, path: str, data: Optional[Dict] = None) -> Any:
        return self._request('PUT', path, data)

    def patch(self, path: str, data: Optional[Dict] = None) -> Any:
        return self._request('PATCH', path, data)

    def delete(self, path: str) -> Any:
        return self._request('DELETE', path)


def new_client(token: str) -> Client:
    return Client(token)
