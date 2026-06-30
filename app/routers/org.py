from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request

from app.services.data_loader import get_org_item, load_org_resource
from app.services.pagination import paginate

router = APIRouter(tags=["Organization"])


def _register_org_routes(resource: str) -> None:
    list_path_v1 = f"/api/{{client_name}}/v1/{resource}"
    list_path_V1 = f"/api/{{client_name}}/V1/{resource}"
    detail_path_v1 = f"/api/{{client_name}}/v1/{resource}/{{xref_code}}"
    detail_path_V1 = f"/api/{{client_name}}/V1/{resource}/{{xref_code}}"

    @router.get(list_path_v1)
    @router.get(list_path_V1)
    def list_items(
        request: Request,
        client_name: str,
        ContextDate: str | None = Query(None),
        pageSize: int | None = Query(None),
        cursor: str | None = Query(None),
        expand: str | None = Query(None),
    ) -> dict[str, Any]:
        items = load_org_resource(client_name, resource)
        data = items if expand else [
            {k: v for k, v in item.items() if k in {"XRefCode", "ShortName", "LongName", "Job", "Address"}}
            for item in items
        ]

        query_params = dict(request.query_params)
        page, paging = paginate(
            data,
            base_path=str(request.url.path),
            query_params=query_params,
            page_size=pageSize,
            cursor=cursor,
        )

        response: dict[str, Any] = {"Data": page}
        if pageSize is not None or cursor or len(data) > len(page):
            response["Paging"] = paging
        return response

    @router.get(detail_path_v1)
    @router.get(detail_path_V1)
    def get_item(
        client_name: str,
        xref_code: str,
        ContextDate: str | None = Query(None),
        expand: str | None = Query(None),
        IncludeChildOrgUnits: bool | None = Query(None),
    ) -> dict[str, Any]:
        item = get_org_item(client_name, resource, xref_code)
        data = dict(item)

        if expand:
            requested = {part.strip() for part in expand.split(",") if part.strip()}
            data = {k: v for k, v in data.items() if k in requested or k in {"XRefCode", "ShortName", "LongName"}}

        if resource == "OrgUnits" and IncludeChildOrgUnits:
            children = [
                child
                for child in load_org_resource(client_name, resource)
                if any(
                    parent.get("ParentOrgUnit", {}).get("XRefCode") == xref_code
                    for parent in child.get("OrgUnitParents", {}).get("Items", [])
                )
            ]
            data["ChildOrgUnits"] = {"Items": children}

        return {"Data": data}


for _resource in ("Departments", "Jobs", "Positions", "OrgUnits", "Locations", "PayGroups"):
    _register_org_routes(_resource)
