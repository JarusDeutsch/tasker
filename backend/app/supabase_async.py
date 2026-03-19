"""
Async Supabase REST client для Cloudflare Workers.
Использует httpx для HTTP-запросов к Supabase PostgREST API.
"""
import httpx
from typing import Any, Optional


class SupabaseAsync:
    """Асинхронный клиент Supabase REST API."""

    def __init__(self, url: str, key: str):
        self.base_url = f"{url.rstrip('/')}/rest/v1"
        self.headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Prefer": "return=representation",
        }

    def table(self, name: str) -> "TableQuery":
        return TableQuery(self, name)


class TableQuery:
    def __init__(self, client: SupabaseAsync, table: str):
        self._client = client
        self._table = table
        self._params: dict[str, str] = {}
        self._order_col: Optional[str] = None
        self._order_desc = False

    def select(self, columns: str = "*") -> "TableQuery":
        self._params["select"] = columns
        return self

    def order(self, column: str, desc: bool = False) -> "TableQuery":
        self._order_col = column
        self._order_desc = desc
        return self

    def eq(self, column: str, value: Any) -> "TableQuery":
        self._params[f"{column}"] = f"eq.{value}"
        return self

    async def execute(self) -> "Result":
        url = f"{self._client.base_url}/{self._table}"
        params = dict(self._params)
        if self._order_col:
            params["order"] = f"{self._order_col}.{'desc' if self._order_desc else 'asc'}"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=self._client.headers, params=params)
            resp.raise_for_status()
            data = resp.json() if resp.content else []
        return Result(data)

    def insert(self, data: dict | list) -> "InsertQuery":
        return InsertQuery(self._client, self._table, data)

    def update(self, data: dict) -> "TableUpdate":
        return TableUpdate(self._client, self._table, data, dict(self._params))

    def delete(self) -> "TableDelete":
        return TableDelete(self._client, self._table, dict(self._params))


class InsertQuery:
    def __init__(self, client: SupabaseAsync, table: str, data: dict | list):
        self._client = client
        self._table = table
        self._data = data

    async def execute(self) -> "Result":
        url = f"{self._client.base_url}/{self._table}"
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=self._client.headers, json=self._data)
            resp.raise_for_status()
            result = resp.json() if resp.content else []
            if isinstance(result, dict):
                result = [result]
        return Result(result)


class TableUpdate:
    def __init__(self, client: SupabaseAsync, table: str, data: dict, params: dict):
        self._client = client
        self._table = table
        self._data = data
        self._params = params

    def eq(self, column: str, value: Any) -> "TableUpdate":
        self._params[f"{column}"] = f"eq.{value}"
        return self

    async def execute(self) -> Result:
        url = f"{self._client.base_url}/{self._table}"
        async with httpx.AsyncClient() as client:
            resp = await client.patch(url, headers=self._client.headers, params=self._params, json=self._data)
            resp.raise_for_status()
            result = resp.json() if resp.content else []
            if isinstance(result, dict):
                result = [result]
        return Result(result)


class TableDelete:
    def __init__(self, client: SupabaseAsync, table: str, params: dict):
        self._client = client
        self._table = table
        self._params = params

    def eq(self, column: str, value: Any) -> "TableDelete":
        self._params[f"{column}"] = f"eq.{value}"
        return self

    async def execute(self) -> Result:
        url = f"{self._client.base_url}/{self._table}"
        async with httpx.AsyncClient() as client:
            resp = await client.delete(url, headers=self._client.headers, params=self._params)
            resp.raise_for_status()
            result = resp.json() if resp.content else []
            if isinstance(result, dict):
                result = [result]
        return Result(result)


class Result:
    def __init__(self, data: list):
        self.data = data
