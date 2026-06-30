from __future__ import annotations

from datetime import datetime
from typing import Any


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y%m%dT%H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def _get_nested(employee: dict[str, Any], key: str) -> Any:
    return employee.get(key)


def _employment_status_group(employee: dict[str, Any]) -> str:
    statuses = _get_nested(employee, "EmploymentStatuses")
    if isinstance(statuses, dict):
        items = statuses.get("Items", [])
        if items:
            status = items[-1].get("EmploymentStatus", {})
            xref = status.get("XRefCode", "")
            if xref in {"TERMINATED", "INACTIVE"}:
                return xref
            return "ACTIVE"
    if employee.get("TerminationDate"):
        return "TERMINATED"
    return "ACTIVE"


def _org_unit_xref(employee: dict[str, Any]) -> str | None:
    org_infos = _get_nested(employee, "OrgUnitInfos")
    if isinstance(org_infos, dict):
        items = org_infos.get("Items", [])
        if items:
            org = items[-1].get("OrgUnit", {})
            return org.get("XRefCode")
    return None


def filter_employees(
    employees: list[dict[str, Any]],
    *,
    employee_number: str | None = None,
    employee_xref_code: str | None = None,
    employment_status_xref_code: str | None = None,
    filter_hire_start_date: str | None = None,
    filter_hire_end_date: str | None = None,
    filter_termination_start_date: str | None = None,
    filter_termination_end_date: str | None = None,
    org_unit_xref_code: str | None = None,
    filter_updated_start_date: str | None = None,
    filter_updated_end_date: str | None = None,
    filter_updated_entities: str | None = None,
) -> list[dict[str, Any]]:
    result = employees

    if employee_number:
        result = [e for e in result if e.get("EmployeeNumber") == employee_number]

    if employee_xref_code:
        result = [e for e in result if e.get("XRefCode") == employee_xref_code]

    if employment_status_xref_code:
        group = employment_status_xref_code.upper()
        result = [e for e in result if _employment_status_group(e) == group]

    hire_start = _parse_date(filter_hire_start_date)
    hire_end = _parse_date(filter_hire_end_date)
    if hire_start or hire_end:
        filtered = []
        for employee in result:
            hire_date = _parse_date(employee.get("HireDate"))
            if not hire_date:
                continue
            if hire_start and hire_date < hire_start:
                continue
            if hire_end and hire_date > hire_end:
                continue
            filtered.append(employee)
        result = filtered

    term_start = _parse_date(filter_termination_start_date)
    term_end = _parse_date(filter_termination_end_date)
    if term_start or term_end:
        filtered = []
        for employee in result:
            term_date = _parse_date(employee.get("TerminationDate"))
            if not term_date:
                continue
            if term_start and term_date < term_start:
                continue
            if term_end and term_date > term_end:
                continue
            filtered.append(employee)
        result = filtered

    if org_unit_xref_code:
        result = [e for e in result if _org_unit_xref(e) == org_unit_xref_code]

    updated_start = _parse_date(filter_updated_start_date)
    updated_end = _parse_date(filter_updated_end_date)
    if updated_start or updated_end:
        entities = None
        if filter_updated_entities:
            entities = {e.strip() for e in filter_updated_entities.split(",") if e.strip()}

        filtered = []
        for employee in result:
            updates = employee.get("_entityUpdates", {})
            if entities:
                candidate_dates = [
                    _parse_date(updates.get(entity))
                    for entity in entities
                    if updates.get(entity)
                ]
            else:
                candidate_dates = [_parse_date(v) for v in updates.values() if v]
                last_updated = _parse_date(employee.get("LastUpdated"))
                if last_updated:
                    candidate_dates.append(last_updated)

            if not candidate_dates:
                continue

            if any(
                (not updated_start or d >= updated_start) and (not updated_end or d <= updated_end)
                for d in candidate_dates
                if d
            ):
                filtered.append(employee)
        result = filtered

    return result


def apply_context_date(data: Any, context_date: str | None) -> Any:
    """Filter effective-dated collection items as-of context_date."""
    if not context_date or not isinstance(data, dict):
        return data

    as_of = _parse_date(context_date)
    if not as_of:
        return data

    if "Items" in data and isinstance(data["Items"], list):
        items = []
        for item in data["Items"]:
            start = _parse_date(item.get("EffectiveStart"))
            end = _parse_date(item.get("EffectiveEnd"))
            if start and as_of < start:
                continue
            if end and as_of > end:
                continue
            items.append(item)
        return {**data, "Items": items or data["Items"][-1:] if data["Items"] else []}

    return data
