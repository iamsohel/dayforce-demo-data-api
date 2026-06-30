from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from app.config import DATA_DIR


def _client_dir(client_name: str) -> Path:
    path = DATA_DIR / client_name.lower()
    if not path.is_dir():
        raise HTTPException(status_code=404, detail=f"Client '{client_name}' not found.")
    return path


def _load_json(client_name: str, filename: str) -> Any:
    path = _client_dir(client_name) / filename
    if not path.is_file():
        raise HTTPException(status_code=404, detail=f"Resource file '{filename}' not found.")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=32)
def load_employees(client_name: str) -> list[dict[str, Any]]:
    data = _load_json(client_name, "employees.json")
    return data.get("employees", data if isinstance(data, list) else [])


@lru_cache(maxsize=32)
def load_org_resource(client_name: str, resource: str) -> list[dict[str, Any]]:
    filename = f"{resource.lower()}.json"
    data = _load_json(client_name, filename)
    return data.get("items", data if isinstance(data, list) else [])


def get_employee(client_name: str, xref_code: str) -> dict[str, Any]:
    for employee in load_employees(client_name):
        if employee.get("XRefCode") == xref_code:
            return employee
    raise HTTPException(status_code=404, detail=f"Employee '{xref_code}' not found.")


def get_org_item(client_name: str, resource: str, xref_code: str) -> dict[str, Any]:
    for item in load_org_resource(client_name, resource):
        if item.get("XRefCode") == xref_code:
            return item
    raise HTTPException(status_code=404, detail=f"{resource} '{xref_code}' not found.")
