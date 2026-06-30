# Dayforce Demo API

Read-only mock of the [Dayforce REST API v1](https://help.dayforce.com/r/documents/Dayforce-RESTful-Web-Services-Developer-Guide) backed by JSON files. Client namespace: **ixora**.

## Quick start

```bash
uv sync
uv run python scripts/seed_data.py
uv run uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`. Interactive docs at `/docs`.

## Base URL

```
http://localhost:8000/api/ixora/v1
```

Both `/v1/` and `/V1/` paths are supported (matching Dayforce).

## Example requests

```bash
# List employee XRefCodes
curl http://localhost:8000/api/ixora/v1/Employees

# Filter by hire date range
curl "http://localhost:8000/api/ixora/v1/Employees?FilterHireStartDate=2024-01-01&FilterHireEndDate=2025-12-31"

# Filter by employment status
curl "http://localhost:8000/api/ixora/v1/Employees?EmploymentStatusXRefCode=ACTIVE"

# Filter by org unit
curl "http://localhost:8000/api/ixora/v1/Employees?OrgUnitXRefCode=OU-ENG"

# Single employee
curl http://localhost:8000/api/ixora/v1/Employees/EMP001

# Employee with expanded sub-entities
curl "http://localhost:8000/api/ixora/v1/Employees/EMP001?expand=Addresses,WorkAssignments,EmploymentStatuses"

# Employee sub-resource
curl http://localhost:8000/api/ixora/v1/Employees/EMP001/WorkAssignments

# Pagination
curl "http://localhost:8000/api/ixora/v1/Employees?pageSize=5"

# Org structure
curl http://localhost:8000/api/ixora/v1/Departments
curl http://localhost:8000/api/ixora/v1/Departments/DEPT-ENG
curl http://localhost:8000/api/ixora/v1/Jobs/JOB-SE
curl http://localhost:8000/api/ixora/v1/Positions/POS-SE1
curl http://localhost:8000/api/ixora/v1/OrgUnits/OU-HQ
curl http://localhost:8000/api/ixora/v1/Locations/LOC-NYC
curl http://localhost:8000/api/ixora/v1/PayGroups/PG-BIWEEKLY
```

## Response format

All responses use the Dayforce envelope:

```json
{
  "Data": [ ... ] | { ... },
  "Paging": { "Next": "http://..." }
}
```

List endpoints return only `XRefCode` per employee. Use `GET /Employees/{XRefCode}` for full employee details.

## Employee filters

| Parameter | Description |
|---|---|
| `EmployeeNumber` | Exact employee number |
| `EmployeeXRefCode` | Exact XRefCode |
| `EmploymentStatusXRefCode` | `ACTIVE`, `INACTIVE`, or `TERMINATED` |
| `FilterHireStartDate` / `FilterHireEndDate` | Hire date range |
| `FilterTerminationStartDate` / `FilterTerminationEndDate` | Termination date range |
| `OrgUnitXRefCode` | Organization unit filter |
| `FilterUpdatedStartDate` / `FilterUpdatedEndDate` | Last-updated date range |
| `filterUpdatedEntities` | Comma-separated entity names (e.g. `WorkAssignments,Addresses`) |
| `ContextDate` | As-of date for effective-dated records |
| `expand` | Comma-separated sub-entities to include |
| `pageSize` / `cursor` | Pagination controls |

## Employee sub-resources

All documented HR sub-resources are available at:

```
GET /api/ixora/v1/Employees/{XRefCode}/{EntityName}
```

Examples: `Addresses`, `Contacts`, `WorkAssignments`, `EmploymentStatuses`, `EmergencyContacts`, `Roles`, `Skills`, `DirectDeposits`, `USFederalTaxes`, and 35+ more.

## Data

Mock data lives in `data/ixora/`. Regenerate with:

```bash
uv run python scripts/seed_data.py
```

25 employees with varied hire dates, org units, and employment statuses (including inactive/terminated). Reference data for departments, jobs, positions, org units, locations, and pay groups.

## Project structure

```
app/
  main.py              FastAPI entry point
  constants.py         Dayforce entity names
  routers/
    employees.py       Employee endpoints
    org.py             Departments, Jobs, Positions, OrgUnits, Locations, PayGroups
  services/
    data_loader.py     JSON file loader
    filter_engine.py   Dayforce filter params
    pagination.py      Cursor-based paging
data/ixora/            Mock JSON data
scripts/seed_data.py   Data generator
```
