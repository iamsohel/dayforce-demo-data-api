from __future__ import annotations

import copy
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request

from app.constants import EMPLOYEE_EXPAND_RESOURCES, EMPLOYEE_SUB_RESOURCES, MASTER_EMPLOYEE_FIELDS
from app.services.data_loader import get_employee, load_employees
from app.services.filter_engine import apply_context_date, filter_employees
from app.services.pagination import paginate

router = APIRouter(tags=["Employees"])


def _strip_internal(employee: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in employee.items() if not k.startswith("_")}


def _master_record(employee: dict[str, Any]) -> dict[str, Any]:
    clean = _strip_internal(employee)
    return {k: v for k, v in clean.items() if k in MASTER_EMPLOYEE_FIELDS or k == "XRefCode"}


def _list_record(employee: dict[str, Any]) -> dict[str, Any]:
    return {"XRefCode": employee["XRefCode"]}


def _detail_record(employee: dict[str, Any]) -> dict[str, Any]:
    return copy.deepcopy(_strip_internal(employee))


def _apply_expand(employee: dict[str, Any], expand: str | None) -> dict[str, Any]:
    record = _master_record(employee)
    if not expand:
        return record

    requested = {part.strip() for part in expand.split(",") if part.strip()}
    clean = _strip_internal(employee)
    for key in requested:
        if key in clean:
            record[key] = clean[key]
        elif key == "GLSplits" and "GLSplit" in clean:
            record["GLSplits"] = clean["GLSplit"]
    return record


def _resolve_sub_resource(employee: dict[str, Any], entity_name: str) -> Any:
    clean = _strip_internal(employee)
    if entity_name in clean:
        return clean[entity_name]
    if entity_name == "GLSplits" and "GLSplit" in clean:
        return clean["GLSplit"]
    if entity_name in EMPLOYEE_SUB_RESOURCES or entity_name in EMPLOYEE_EXPAND_RESOURCES:
        return {"DateInsertBehavior": "None", "Items": []}
    raise HTTPException(status_code=404, detail=f"Unknown employee entity '{entity_name}'.")


@router.get("/api/{client_name}/v1/Employees")
@router.get("/api/{client_name}/V1/Employees")
def list_employees(
    request: Request,
    client_name: str,
    ContextDate: str | None = Query(None),
    EmployeeNumber: str | None = Query(None),
    EmployeeXRefCode: str | None = Query(None),
    EmploymentStatusXRefCode: str | None = Query(None),
    FilterHireStartDate: str | None = Query(None),
    FilterHireEndDate: str | None = Query(None),
    FilterTerminationStartDate: str | None = Query(None),
    FilterTerminationEndDate: str | None = Query(None),
    OrgUnitXRefCode: str | None = Query(None),
    FilterUpdatedStartDate: str | None = Query(None),
    FilterUpdatedEndDate: str | None = Query(None),
    filterUpdatedStartDate: str | None = Query(None),
    filterUpdatedEndDate: str | None = Query(None),
    filterUpdatedEntities: str | None = Query(None),
    pageSize: int | None = Query(None),
    cursor: str | None = Query(None),
    expand: str | None = Query(None),
):
    employees = load_employees(client_name)
    filtered = filter_employees(
        employees,
        employee_number=EmployeeNumber,
        employee_xref_code=EmployeeXRefCode,
        employment_status_xref_code=EmploymentStatusXRefCode,
        filter_hire_start_date=FilterHireStartDate,
        filter_hire_end_date=FilterHireEndDate,
        filter_termination_start_date=FilterTerminationStartDate,
        filter_termination_end_date=FilterTerminationEndDate,
        org_unit_xref_code=OrgUnitXRefCode,
        filter_updated_start_date=FilterUpdatedStartDate or filterUpdatedStartDate,
        filter_updated_end_date=FilterUpdatedEndDate or filterUpdatedEndDate,
        filter_updated_entities=filterUpdatedEntities,
    )

    data = [_list_record(employee) for employee in filtered]

    query_params = dict(request.query_params)
    page, paging = paginate(
        data,
        base_path=str(request.url.path),
        query_params=query_params,
        page_size=pageSize,
        cursor=cursor,
    )

    response: dict[str, Any] = {"Data": page}
    if pageSize is not None or cursor or len(filtered) > len(page):
        response["Paging"] = paging
    return response


@router.get("/api/{client_name}/v1/Employees/{xref_code}")
@router.get("/api/{client_name}/V1/Employees/{xref_code}")
def get_employee_detail(
    client_name: str,
    xref_code: str,
    ContextDate: str | None = Query(None),
    ContextDateRangeFrom: str | None = Query(None),
    ContextDateRangeTo: str | None = Query(None),
    expand: str | None = Query(None),
):
    employee = get_employee(client_name, xref_code)
    if expand:
        data = _apply_expand(employee, expand)
    else:
        data = _detail_record(employee)

    if ContextDate:
        for key in list(data.keys()):
            if key in EMPLOYEE_SUB_RESOURCES or key in {"GLSplits", "GLSplit"}:
                data[key] = apply_context_date(data[key], ContextDate)

    return {"Data": data}


@router.get("/api/{client_name}/v1/Employees/{xref_code}/{entity_name}")
@router.get("/api/{client_name}/V1/Employees/{xref_code}/{entity_name}")
def get_employee_sub_resource(
    client_name: str,
    xref_code: str,
    entity_name: str,
    ContextDate: str | None = Query(None),
    ContextDateRangeFrom: str | None = Query(None),
    ContextDateRangeTo: str | None = Query(None),
):
    employee = get_employee(client_name, xref_code)
    data = copy.deepcopy(_resolve_sub_resource(employee, entity_name))
    data = apply_context_date(data, ContextDate)
    return {"Data": data}
