# Dayforce API Guide — Getting All Employee HR Data

This document captures how the [Dayforce REST API v1](https://help.dayforce.com/r/documents/Dayforce-RESTful-Web-Services-Developer-Guide) retrieves employee HR data, how to replicate that pattern in the local mock API (`dayforce-demo-api`), and how nested API responses map to flat Excel-style columns.

**Client namespace used in this project:** `ixora`  
**Local base URL:** `http://localhost:8003/api/ixora/v1`

---

## Table of Contents

1. [Core Concept: Two-Step Retrieval](#core-concept-two-step-retrieval)
2. [Step 1 — List Employee XRefCodes](#step-1--list-employee-xrefcodes)
3. [Step 2 — Get Employee Details](#step-2--get-employee-details)
4. [Expand vs Sub-Resource Endpoints](#expand-vs-sub-resource-endpoints)
5. [All HR Sub-Resources](#all-hr-sub-resources)
6. [What Data Is NOT in the Employees API](#what-data-is-not-in-the-employees-api)
7. [Org / Reference Data Endpoints](#org--reference-data-endpoints)
8. [Excel Column → API Field Mapping](#excel-column--api-field-mapping)
9. [Mock API Coverage](#mock-api-coverage)
10. [Fetching All Data Locally](#fetching-all-data-locally)
11. [Real Dayforce vs Mock Differences](#real-dayforce-vs-mock-differences)
12. [Response Shape Reference](#response-shape-reference)
13. [Recommended Integration Flow](#recommended-integration-flow)
14. [Open Items](#open-items)

---

## Core Concept: Two-Step Retrieval

Dayforce does **not** return full employee records in a single bulk list call. The intended pattern ([RESTful Retrieve Employee HR Data](https://help.dayforce.com/r/documents/Dayforce-Web-Services-Introduction-Guide/RESTful-Retrieve-Employee-HR-Data)) mirrors the older SOAP operations:

1. **Query** for employee identifiers (`XRefCode`) that match your criteria.
2. **Fetch** each employee individually in a separate request.

```
┌─────────────┐     GET /Employees?filters...      ┌──────────────┐
│  Your App   │ ─────────────────────────────────► │   Dayforce   │
│             │ ◄───────────────────────────────── │              │
└─────────────┘   [{XRefCode}, {XRefCode}, ...]    └──────────────┘
       │
       │  For each XRefCode:
       ▼
┌─────────────┐   GET /Employees/{XRefCode}?expand=...   ┌──────────────┐
│  Your App   │ ───────────────────────────────────────► │   Dayforce   │
│             │ ◄─────────────────────────────────────── │              │
└─────────────┘   { master fields + expanded entities } └──────────────┘
```

This is by design. Unlike SOAP batch operations, REST detail retrieval is **one request per employee**.

---

## Step 1 — List Employee XRefCodes

### Endpoint

```
GET https://www.dayforcehcm.com/api/{clientName}/v1/Employees
```

Both `/v1/` and `/V1/` are accepted (Dayforce is case-insensitive on this segment).

### Response (official Dayforce)

```json
{
  "Data": [
    { "XRefCode": "7734" },
    { "XRefCode": "8089" },
    { "XRefCode": "84003" }
  ]
}
```

The list endpoint returns **only `XRefCode`** — not names, departments, or other fields.

### Filter Query Parameters

| Parameter | Description |
|---|---|
| `ContextDate` | As-of date for effective-dated records (defaults to today) |
| `EmployeeNumber` | Exact employee number |
| `EmployeeXRefCode` | Exact XRefCode |
| `EmploymentStatusXRefCode` | `ACTIVE`, `INACTIVE`, or `TERMINATED` |
| `FilterHireStartDate` | Hired on or after this date |
| `FilterHireEndDate` | Hired on or before this date |
| `FilterTerminationStartDate` | Terminated on or after this date |
| `FilterTerminationEndDate` | Terminated on or before this date |
| `OrgUnitXRefCode` | Filter by organization unit |
| `FilterUpdatedStartDate` | Updated on or after this date |
| `FilterUpdatedEndDate` | Updated on or before this date |
| `filterUpdatedEntities` | Comma-separated entity names (requires updated date range) |
| `pageSize` | Page size for pagination |
| `cursor` | Cursor for next page |

### Example — employees hired in a date range

```
GET /api/ixora/v1/Employees?FilterHireStartDate=2024-01-01&FilterHireEndDate=2025-12-31
```

### Example — only active employees

```
GET /api/ixora/v1/Employees?EmploymentStatusXRefCode=ACTIVE
```

### Example — employees updated in a specific period (specific entities)

```
GET /api/ixora/v1/Employees?FilterUpdatedStartDate=2026-01-01&FilterUpdatedEndDate=2026-06-30&filterUpdatedEntities=EmploymentStatuses,WorkAssignments,Addresses
```

Source: [REST Services for Retrieving Employee Information](https://help.dayforce.com/r/documents/Dayforce-RESTful-Web-Services-Developer-Guide/REST-Services-for-Retrieving-Employee-Information)

---

## Step 2 — Get Employee Details

### Endpoint

```
GET https://www.dayforcehcm.com/api/{clientName}/v1/Employees/{XRefCode}
```

### Default response (real Dayforce — master record only)

Without `expand`, Dayforce returns **high-level master fields only**:

```json
{
  "Data": {
    "BioExempt": false,
    "BirthDate": "2017-01-02T00:00:00",
    "Culture": { "XRefCode": "en-US", "ShortName": "English (US)", "LongName": "English (US)" },
    "Gender": "M",
    "HireDate": "2017-02-02T00:00:00",
    "HomePhone": "111 222 3456",
    "OriginalHireDate": "2017-02-02T00:00:00",
    "PhotoExempt": false,
    "RequiresExitInterview": false,
    "SocialSecurityNumber": "111221234",
    "StartDate": "2017-02-02T00:00:00",
    "FirstTimeAccessEmailSentCount": 0,
    "FirstTimeAccessVerificationAttempts": 0,
    "SendFirstTimeAccessEmail": false,
    "PreStartDate": "2017-01-27T00:00:00",
    "PayrollKey": "ICP_Key",
    "LoginId": "first.last",
    "XRefCode": "abc123",
    "DisplayName": "First Middle Last",
    "FirstName": "First",
    "LastName": "Last"
  }
}
```

Nested collections like `WorkAssignments`, `Addresses`, and `EmploymentStatuses` are **not included by default**.

### Master employee fields (Dayforce)

| Field | Description |
|---|---|
| `XRefCode` | Unique employee identifier |
| `EmployeeNumber` | Employee number |
| `FirstName`, `MiddleName`, `LastName` | Name |
| `DisplayName` | Full display name |
| `LoginId` | System login |
| `Email` | Primary email |
| `HomePhone`, `MobilePhone` | Phone numbers |
| `Gender` | Gender code |
| `BirthDate` | Date of birth |
| `HireDate`, `OriginalHireDate`, `StartDate`, `PreStartDate` | Employment dates |
| `TerminationDate` | Termination date (if applicable) |
| `SocialSecurityNumber` | SSN |
| `Culture` | Language/culture reference |
| `PayrollKey` | Payroll system key |
| `LastUpdated` | Last update timestamp |
| `BioExempt`, `PhotoExempt`, `RequiresExitInterview` | Flags |
| `FirstTimeAccessEmailSentCount`, `FirstTimeAccessVerificationAttempts`, `SendFirstTimeAccessEmail` | Onboarding flags |

### ContextDate — point-in-time data

```
GET /api/{clientName}/v1/Employees/{XRefCode}?ContextDate=2025-06-01
```

Returns employee data as it was effective on that date. Important for effective-dated sub-entities (work assignments, statuses, addresses).

---

## Expand vs Sub-Resource Endpoints

There are **two ways** to get nested HR data for an employee.

### Method 1 — `expand` query parameter (recommended for bulk detail fetch)

```
GET /api/{clientName}/v1/Employees/{XRefCode}?expand=Addresses,Contacts,WorkAssignments,EmploymentStatuses
```

Returns the master record **plus** the requested nested entities in a single response.

Example for a typical HR export:

```
GET /api/{clientName}/v1/Employees/{XRefCode}?expand=Addresses,Contacts,WorkAssignments,EmploymentStatuses,EmploymentTypes,OrgUnitInfos,EmployeeManagers,EmployeeWorkAssignmentManagers,EmergencyContacts,DirectDeposits,CompensationSummary,MaritalStatuses,Ethnicities,Roles,Skills,USFederalTaxes,USStateTaxes,USTaxStatuses,Locations
```

Source: [RESTful Get Employee HR Details](https://help.dayforce.com/r/documents/Dayforce-Web-Services-Introduction-Guide/RESTful-Get-Employee-HR-Details)

### Method 2 — Sub-resource endpoints (one entity per call)

```
GET /api/{clientName}/v1/Employees/{XRefCode}/WorkAssignments
GET /api/{clientName}/v1/Employees/{XRefCode}/EmploymentStatuses
GET /api/{clientName}/v1/Employees/{XRefCode}/Addresses
```

Useful when you only need one entity type, or when building incremental sync per entity.

Sub-resources also support:

- `ContextDate`
- `ContextDateRangeFrom`
- `ContextDateRangeTo`

---

## All HR Sub-Resources

These entities can be expanded or fetched via sub-resource URLs:

| Entity | Description |
|---|---|
| `Addresses` | Home/mailing addresses |
| `AuthorizationAssignments` | Access authorization assignments |
| `CANFederalTaxes` | Canadian federal taxes |
| `CANStateTaxes` | Canadian provincial taxes |
| `CANTaxStatuses` | Canadian tax filing status |
| `ClockDeviceGroups` | Time clock device group assignments |
| `CompensationSummary` | Historical compensation / base rate changes |
| `Contacts` | Typed contact info (email, mobile, etc.) |
| `Courses` | Course assignments |
| `DirectDeposits` | Bank direct deposit info |
| `DocumentManagementSecurityGroups` | Document security groups |
| `EIRates` | Legal entity and premium rate info |
| `EmergencyContacts` | Emergency contact records |
| `EmployeeManagers` | Manager assignments |
| `EmployeePronouns` | Employee pronouns |
| `EmployeeProperties` | Custom employee properties |
| `EmployeePayAdjustCodeGroups` | Pay adjustment code groups |
| `EmployeeWorkAssignmentManagers` | Direct manager per work assignment |
| `EmploymentAgreements` | Employment agreements |
| `EmploymentStatuses` | Active / Inactive / Terminated status history |
| `EmploymentTypes` | Regular, contractor, pensioner, etc. |
| `Ethnicities` | Ethnicity records |
| `GLSplit` / `GLSplits` | General ledger split data |
| `HealthWellnessDetails` | Health and wellness info |
| `HighlyCompensatedEmployees` | Highly compensated indicator |
| `HRIncidents` | HR incident records |
| `LaborDefaults` | Labor default settings |
| `Locations` | Location and authority assignments |
| `MaritalStatuses` | Marital status history |
| `OnboardingPolicies` | Onboarding policy assignments |
| `OrgUnitInfos` | Organization unit assignments |
| `PayGradeRates` | Pay grade rates |
| `PerformanceRatings` | Performance ratings |
| `Roles` | System role assignments |
| `Skills` | Skills and proficiency levels |
| `SSOAccounts` | Single sign-on accounts |
| `TrainingPrograms` | Training program assignments |
| `UnionMemberships` | Union membership records |
| `UserPayAdjustCodeGroups` | User pay adjustment groups |
| `USFederalTaxes` | US federal tax info |
| `USStateTaxes` | US state tax info |
| `USTaxStatuses` | US tax filing status |
| `WorkAssignments` | Position, job, department, location, pay group |
| `WorkContracts` | Work contracts and patterns |

---

## What Data Is NOT in the Employees API

Per [RESTful Retrieve Employee HR Data](https://help.dayforce.com/r/documents/Dayforce-Web-Services-Introduction-Guide/RESTful-Retrieve-Employee-HR-Data):

> The data available in the Employees resource is limited to employee HR data. Employee data related to **benefits**, **payroll**, or **workforce management** isn't available in the Employees resource.

If your Excel includes benefits enrollment, pay statements, time punches, or schedule data, those require **different Dayforce API resources** — not the Employees endpoint.

---

## Org / Reference Data Endpoints

Work assignment records reference org entities by `XRefCode`. To resolve full names/details, use these top-level endpoints:

| Resource | List | Detail |
|---|---|---|
| Departments | `GET /api/{client}/v1/Departments` | `GET /api/{client}/v1/Departments/{XRefCode}` |
| Jobs | `GET /api/{client}/v1/Jobs` | `GET /api/{client}/v1/Jobs/{XRefCode}` |
| Positions | `GET /api/{client}/v1/Positions` | `GET /api/{client}/v1/Positions/{XRefCode}` |
| Org Units | `GET /api/{client}/v1/OrgUnits` | `GET /api/{client}/v1/OrgUnits/{XRefCode}` |
| Locations | `GET /api/{client}/v1/Locations` | `GET /api/{client}/v1/Locations/{XRefCode}` |
| Pay Groups | `GET /api/{client}/v1/PayGroups` | `GET /api/{client}/v1/PayGroups/{XRefCode}` |

In `WorkAssignments`, you typically get `ShortName` inline — org endpoints are only needed when you want full detail (address, hierarchy, legal entities).

---

## Excel Column → API Field Mapping

Dayforce returns **nested JSON**. Excel is **flat rows**. To build a spreadsheet you must flatten the response, usually taking the **current/effective** item from each `Items[]` collection.

### Master record columns

| Excel column | JSON path |
|---|---|
| XRefCode | `XRefCode` |
| Employee Number | `EmployeeNumber` |
| First Name | `FirstName` |
| Middle Name | `MiddleName` |
| Last Name | `LastName` |
| Display Name | `DisplayName` |
| Login ID | `LoginId` |
| Email | `Email` |
| Home Phone | `HomePhone` |
| Mobile Phone | `MobilePhone` |
| Gender | `Gender` |
| Birth Date | `BirthDate` |
| Hire Date | `HireDate` |
| Original Hire Date | `OriginalHireDate` |
| Start Date | `StartDate` |
| Pre-Start Date | `PreStartDate` |
| Termination Date | `TerminationDate` |
| SSN | `SocialSecurityNumber` |
| Payroll Key | `PayrollKey` |
| Last Updated | `LastUpdated` |
| Culture | `Culture.XRefCode` |

### Work / org columns (from `WorkAssignments`)

| Excel column | JSON path |
|---|---|
| Department | `WorkAssignments.Items[0].Department.ShortName` |
| Department Code | `WorkAssignments.Items[0].Department.XRefCode` |
| Job Title | `WorkAssignments.Items[0].Job.ShortName` |
| Job Code | `WorkAssignments.Items[0].Job.XRefCode` |
| Position | `WorkAssignments.Items[0].Position.ShortName` |
| Position Code | `WorkAssignments.Items[0].Position.XRefCode` |
| Location | `WorkAssignments.Items[0].Location.ShortName` |
| Pay Group | `WorkAssignments.Items[0].PayGroup.ShortName` |
| Primary Assignment | `WorkAssignments.Items[0].IsPrimary` |
| Assignment Effective Start | `WorkAssignments.Items[0].EffectiveStart` |

### Status / type columns

| Excel column | JSON path |
|---|---|
| Employment Status | `EmploymentStatuses.Items[0].EmploymentStatus.XRefCode` |
| Employment Status Name | `EmploymentStatuses.Items[0].EmploymentStatus.ShortName` |
| Employment Type | `EmploymentTypes.Items[0].EmploymentType.XRefCode` |
| Org Unit | `OrgUnitInfos.Items[0].OrgUnit.ShortName` |
| Org Unit Code | `OrgUnitInfos.Items[0].OrgUnit.XRefCode` |

### Manager columns

| Excel column | JSON path |
|---|---|
| Manager XRefCode | `EmployeeManagers.Items[0].Manager.XRefCode` |
| Manager Name | `EmployeeManagers.Items[0].Manager.DisplayName` |
| Work Assignment Manager | `EmployeeWorkAssignmentManagers.Items[0].Manager.XRefCode` |

### Address columns (from `Addresses`)

| Excel column | JSON path |
|---|---|
| Address Line 1 | `Addresses.Items[0].Address1` |
| City | `Addresses.Items[0].City` |
| State | `Addresses.Items[0].State.XRefCode` |
| Postal Code | `Addresses.Items[0].PostalCode` |
| Country | `Addresses.Items[0].Country.XRefCode` |
| Address Type | `Addresses.Items[0].AddressType.XRefCode` |

### Contact columns (from `Contacts`)

| Excel column | JSON path |
|---|---|
| Email (typed) | `Contacts.Items[n].ContactInformation` where type = `EMAIL` |
| Mobile (typed) | `Contacts.Items[n].ContactInformation` where type = `MOBILE` |

### Compensation / tax columns

| Excel column | JSON path |
|---|---|
| Base Rate / Salary | `CompensationSummary.Items[0].BaseRate` |
| Currency | `CompensationSummary.Items[0].Currency.XRefCode` |
| Federal Filing Status | `USFederalTaxes.Items[0].FederalFilingStatus.XRefCode` |
| Federal Exemptions | `USFederalTaxes.Items[0].FederalExemptions` |
| State | `USStateTaxes.Items[0].State.XRefCode` |
| State Filing Status | `USStateTaxes.Items[0].StateFilingStatus.XRefCode` |
| Bank Name | `DirectDeposits.Items[0].BankName` |
| Account Number | `DirectDeposits.Items[0].AccountNumber` |
| Routing Number | `DirectDeposits.Items[0].RoutingNumber` |

### Other common columns

| Excel column | JSON path |
|---|---|
| Marital Status | `MaritalStatuses.Items[0].MaritalStatus.XRefCode` |
| Ethnicity | `Ethnicities.Items[0].Ethnicity.XRefCode` |
| Role | `Roles.Items[0].Role.ShortName` |
| Skill | `Skills.Items[0].Skill.ShortName` |
| Emergency Contact Name | `EmergencyContacts.Items[0].FirstName` + `LastName` |
| Emergency Contact Phone | `EmergencyContacts.Items[0].HomePhone` |

### Important: `Items[]` is not a plain array

Collections in Dayforce use the `HrCollection` shape:

```json
{
  "DateInsertBehavior": "None",
  "Items": [
    { "...actual record..." }
  ]
}
```

Always read data from `.Items[]`, not from the parent key directly.

For effective-dated entities, use the item where `EffectiveStart <= ContextDate` and (`EffectiveEnd` is null or `EffectiveEnd >= ContextDate`). The mock API's filter engine applies `ContextDate` when provided.

---

## Mock API Coverage

This project (`dayforce-demo-api`) is a read-only FastAPI mock backed by JSON files in `data/ixora/`.

### Endpoints implemented

| Endpoint | Behavior |
|---|---|
| `GET /api/{client}/v1/Employees` | Returns `[{ "XRefCode": "..." }]` only |
| `GET /api/{client}/v1/Employees/{XRefCode}` | Returns **full employee** with all sub-entities |
| `GET /api/{client}/v1/Employees/{XRefCode}/{Entity}` | Returns one sub-resource |
| `GET /api/{client}/v1/Departments` | Org reference data |
| `GET /api/{client}/v1/Jobs` | Org reference data |
| `GET /api/{client}/v1/Positions` | Org reference data |
| `GET /api/{client}/v1/OrgUnits` | Org reference data |
| `GET /api/{client}/v1/Locations` | Org reference data |
| `GET /api/{client}/v1/PayGroups` | Org reference data |

### Mock data

- **25 employees** with varied hire dates, org units, and statuses (active, inactive, terminated)
- All 45+ employee sub-resource keys present (some with empty `Items[]`)
- Reference data for departments, jobs, positions, org units, locations, pay groups

Regenerate mock data:

```bash
uv run python scripts/seed_data.py
```

Start server:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8003
```

Interactive docs: `http://localhost:8003/docs`

---

## Fetching All Data Locally

A helper script follows the real Dayforce two-step pattern:

```bash
# Full nested JSON for all employees
uv run python scripts/fetch_all_employees.py

# Flattened rows (Excel-like columns)
uv run python scripts/fetch_all_employees.py --flat

# Save to file
uv run python scripts/fetch_all_employees.py --flat --output employees_export.json
```

### Manual curl example

```bash
# Step 1: get all XRefCodes
curl http://localhost:8003/api/ixora/v1/Employees

# Step 2: get one employee's full detail
curl http://localhost:8003/api/ixora/v1/Employees/EMP001

# Step 2 (real Dayforce): with expand
curl "https://www.dayforcehcm.com/api/{client}/v1/Employees/EMP001?expand=WorkAssignments,EmploymentStatuses,Addresses"

# Sub-resource (works on both real and mock)
curl http://localhost:8003/api/ixora/v1/Employees/EMP001/WorkAssignments
```

---

## Real Dayforce vs Mock Differences

| Behavior | Real Dayforce | This Mock |
|---|---|---|
| List endpoint response | `XRefCode` only | `XRefCode` only ✅ |
| Detail without `expand` | Master fields only | **Full record** (all sub-entities) |
| Detail with `expand` | Master + requested entities | Master + requested entities ✅ |
| Sub-resource endpoints | Per-entity fetch | Per-entity fetch ✅ |
| Authentication | Required (OAuth/Bearer) | None |
| Pagination | `Paging.Next` with cursor | Same shape ✅ |
| Filters | All documented params | All documented params ✅ |
| Benefits / Payroll / WFM | Separate APIs | Not implemented |

The main difference: the mock returns **everything** on `GET /Employees/{XRefCode}` without needing `expand`. On real Dayforce you **must** pass `expand` or call sub-resource endpoints to get nested data.

---

## Response Shape Reference

All responses use the Dayforce envelope:

```json
{
  "Data": [ ... ] | { ... },
  "Paging": {
    "Next": "http://host/api/ixora/v1/Employees?pageSize=5&cursor=5"
  }
}
```

`Paging` is only present when pagination is active.

### Sample flat row (what Excel typically looks like)

```json
{
  "XRefCode": "EMP001",
  "EmployeeNumber": "IX10000",
  "FirstName": "Jane",
  "LastName": "Doe",
  "Email": "jane.doe@ixora.com",
  "HireDate": "2026-05-25T00:00:00",
  "EmploymentStatus": "ACTIVE",
  "Department": "Human Resources",
  "Job": "Software Engineer",
  "Position": "SE I",
  "Location": "New York",
  "PayGroup": "Bi-Weekly",
  "OrgUnit": "Ixora HQ",
  "BaseRate": 75000
}
```

This flat shape is produced by `scripts/fetch_all_employees.py --flat`.

---

## Recommended Integration Flow

For building an Excel export or data warehouse sync from Dayforce:

```
1. Authenticate (real Dayforce only)
      ↓
2. GET /Employees?EmploymentStatusXRefCode=ACTIVE&FilterUpdatedStartDate=...
      → collect all XRefCodes (paginate via Paging.Next)
      ↓
3. For each XRefCode:
      GET /Employees/{XRefCode}?expand=WorkAssignments,EmploymentStatuses,Addresses,...
      → flatten nested Items[] into one row
      ↓
4. (Optional) GET /Departments, /Jobs, /Positions for reference lookups
      ↓
5. Write rows to Excel / CSV / database
```

### Incremental sync

Use `FilterUpdatedStartDate` + `FilterUpdatedEndDate` + `filterUpdatedEntities` on the list endpoint to find employees whose specific entities changed, then re-fetch only those employees' details.

---

## Open Items

To complete an **exact** Excel column mapping:

1. Add the `.xlsx` file to the project, or paste the column headers from row 1.
2. Each column will be mapped to the precise Dayforce JSON path.
3. `scripts/seed_data.py` can be updated so mock data matches the Excel structure.
4. A dedicated CSV/Excel export endpoint can be added if needed.

---

## Project Structure

```
dayforce-demo-api/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── constants.py         # Sub-resource names, master fields
│   ├── routers/
│   │   ├── employees.py     # Employee list, detail, sub-resources
│   │   └── org.py           # Departments, Jobs, Positions, etc.
│   └── services/
│       ├── data_loader.py   # JSON file loader
│       ├── filter_engine.py # Dayforce filter params
│       └── pagination.py    # Cursor-based paging
├── data/ixora/              # Mock JSON data
│   ├── employees.json
│   ├── departments.json
│   ├── jobs.json
│   ├── positions.json
│   ├── orgunits.json
│   ├── locations.json
│   └── paygroups.json
├── scripts/
│   ├── seed_data.py         # Generate mock data
│   └── fetch_all_employees.py  # Two-step fetch + flatten
├── README.md
└── DAYFORCE_API_GUIDE.md    # This file
```

---

## References

- [Dayforce RESTful Web Services Developer Guide](https://help.dayforce.com/r/documents/Dayforce-RESTful-Web-Services-Developer-Guide)
- [REST Services for Retrieving Employee Information](https://help.dayforce.com/r/documents/Dayforce-RESTful-Web-Services-Developer-Guide/REST-Services-for-Retrieving-Employee-Information)
- [RESTful Retrieve Employee HR Data](https://help.dayforce.com/r/documents/Dayforce-Web-Services-Introduction-Guide/RESTful-Retrieve-Employee-HR-Data)
- [RESTful Get Employee HR Details](https://help.dayforce.com/r/documents/Dayforce-Web-Services-Introduction-Guide/RESTful-Get-Employee-HR-Details)
