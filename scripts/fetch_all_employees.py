"""
Fetch all employee HR data using the Dayforce two-step pattern:

  1. GET /api/{client}/v1/Employees          -> list of XRefCodes
  2. GET /api/{client}/v1/Employees/{code}   -> full detail per employee

Works against the local mock API or real Dayforce (with auth).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

# All expand entities from Dayforce docs (use on real API for selective fetch).
ALL_EXPAND = (
    "Addresses,Contacts,WorkAssignments,EmploymentStatuses,EmploymentTypes,"
    "OrgUnitInfos,EmployeeManagers,EmployeeWorkAssignmentManagers,EmergencyContacts,"
    "DirectDeposits,USFederalTaxes,USStateTaxes,USTaxStatuses,MaritalStatuses,"
    "Ethnicities,Roles,Skills,CompensationSummary,Locations"
)


def get_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    req = Request(url, headers=headers or {})
    with urlopen(req) as resp:
        return json.loads(resp.read().decode())


def first_item(collection: dict | None, *path: str) -> Any:
    if not collection or not isinstance(collection, dict):
        return None
    items = collection.get("Items", [])
    if not items:
        return None
    node = items[0]
    for key in path:
        node = node.get(key) if isinstance(node, dict) else None
        if node is None:
            return None
    return node


def flatten_employee(emp: dict[str, Any]) -> dict[str, Any]:
    """Map nested Dayforce JSON to flat Excel-like columns."""
    return {
        "XRefCode": emp.get("XRefCode"),
        "EmployeeNumber": emp.get("EmployeeNumber"),
        "FirstName": emp.get("FirstName"),
        "MiddleName": emp.get("MiddleName"),
        "LastName": emp.get("LastName"),
        "DisplayName": emp.get("DisplayName"),
        "Email": emp.get("Email"),
        "HomePhone": emp.get("HomePhone"),
        "MobilePhone": emp.get("MobilePhone"),
        "Gender": emp.get("Gender"),
        "BirthDate": emp.get("BirthDate"),
        "HireDate": emp.get("HireDate"),
        "OriginalHireDate": emp.get("OriginalHireDate"),
        "StartDate": emp.get("StartDate"),
        "TerminationDate": emp.get("TerminationDate"),
        "EmploymentStatus": first_item(emp.get("EmploymentStatuses"), "EmploymentStatus", "XRefCode"),
        "EmploymentType": first_item(emp.get("EmploymentTypes"), "EmploymentType", "XRefCode"),
        "Department": first_item(emp.get("WorkAssignments"), "Department", "ShortName"),
        "Job": first_item(emp.get("WorkAssignments"), "Job", "ShortName"),
        "Position": first_item(emp.get("WorkAssignments"), "Position", "ShortName"),
        "Location": first_item(emp.get("WorkAssignments"), "Location", "ShortName"),
        "PayGroup": first_item(emp.get("WorkAssignments"), "PayGroup", "ShortName"),
        "OrgUnit": first_item(emp.get("OrgUnitInfos"), "OrgUnit", "ShortName"),
        "Manager": first_item(emp.get("EmployeeManagers"), "Manager", "XRefCode"),
        "Address1": first_item(emp.get("Addresses"), "Address1"),
        "City": first_item(emp.get("Addresses"), "City"),
        "State": first_item(emp.get("Addresses"), "State", "XRefCode"),
        "PostalCode": first_item(emp.get("Addresses"), "PostalCode"),
        "MaritalStatus": first_item(emp.get("MaritalStatuses"), "MaritalStatus", "XRefCode"),
        "BaseRate": first_item(emp.get("CompensationSummary"), "BaseRate"),
        "LastUpdated": emp.get("LastUpdated"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch all employees via Dayforce REST pattern")
    parser.add_argument("--base-url", default="http://127.0.0.1:8003", help="API host")
    parser.add_argument("--client", default="ixora", help="Client namespace")
    parser.add_argument(
        "--expand",
        default="",
        help="Comma-separated expand list (real Dayforce). Mock API returns full detail without expand.",
    )
    parser.add_argument("--flat", action="store_true", help="Print flattened rows instead of full JSON")
    parser.add_argument("--output", help="Write JSON array to file")
    args = parser.parse_args()

    base = f"{args.base_url.rstrip('/')}/api/{args.client}/v1"
    list_url = f"{base}/Employees"

    try:
        list_resp = get_json(list_url)
    except (HTTPError, URLError) as exc:
        print(f"Failed to list employees: {exc}", file=sys.stderr)
        sys.exit(1)

    xref_codes = [row["XRefCode"] for row in list_resp.get("Data", [])]
    print(f"Found {len(xref_codes)} employees", file=sys.stderr)

    employees: list[dict[str, Any]] = []
    for xref in xref_codes:
        params = {}
        if args.expand:
            params["expand"] = args.expand
        detail_url = f"{base}/Employees/{xref}"
        if params:
            detail_url += "?" + urlencode(params)
        detail_resp = get_json(detail_url)
        employees.append(detail_resp["Data"])

    if args.flat:
        rows = [flatten_employee(emp) for emp in employees]
        print(json.dumps(rows, indent=2))
    else:
        print(json.dumps(employees, indent=2))

    if args.output:
        payload = [flatten_employee(e) for e in employees] if args.flat else employees
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"Wrote {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
