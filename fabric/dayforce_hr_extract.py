# Databricks notebook source
# MAGIC %md
# MAGIC # Dayforce HR Full Extract
# MAGIC
# MAGIC Pulls all employee HR data and org reference (seed) data from:
# MAGIC - **mock** — local `dayforce-demo-api` server (default)
# MAGIC - **dayforce** — real Dayforce REST API (set token + base URL)
# MAGIC - **local_seed** — read JSON files from `data/ixora/` (no HTTP)
# MAGIC
# MAGIC Output: Spark DataFrames (or pandas if Spark unavailable) matching Excel-style flat columns.

# COMMAND ----------

# --- CONFIG (edit for your environment) ---

DATA_SOURCE = "mock"  # "mock" | "dayforce" | "local_seed"

# Mock API (dayforce-demo-api)
MOCK_BASE_URL = "http://127.0.0.1:8003"
CLIENT_NAME = "ixora"

# Real Dayforce (used when DATA_SOURCE == "dayforce")
DAYFORCE_BASE_URL = "https://www.dayforcehcm.com"
DAYFORCE_ACCESS_TOKEN = ""  # Bearer token from Dayforce auth

# Local seed JSON path (used when DATA_SOURCE == "local_seed")
# In Fabric: upload data/ixora/*.json to lakehouse Files and set this path
LOCAL_SEED_DIR = "data/ixora"

# Optional employee list filters (Dayforce query params)
EMPLOYEE_FILTERS = {
    # "EmploymentStatusXRefCode": "ACTIVE",
    # "FilterHireStartDate": "2024-01-01",
}

# Real Dayforce requires expand on detail; mock returns full record without it
EMPLOYEE_EXPAND = (
    "Addresses,Contacts,WorkAssignments,EmploymentStatuses,EmploymentTypes,"
    "OrgUnitInfos,EmployeeManagers,EmployeeWorkAssignmentManagers,EmergencyContacts,"
    "DirectDeposits,USFederalTaxes,USStateTaxes,USTaxStatuses,MaritalStatuses,"
    "Ethnicities,Roles,Skills,CompensationSummary,Locations"
)

ORG_RESOURCES = ("Departments", "Jobs", "Positions", "OrgUnits", "Locations", "PayGroups")

# COMMAND ----------

import json
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import requests

# COMMAND ----------


def _ref(node: dict | None, *keys: str, field: str = "XRefCode") -> Any:
    """Walk nested dict and return a leaf field (default XRefCode)."""
    cur: Any = node
    for key in keys:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
    if isinstance(cur, dict):
        return cur.get(field)
    return cur


def _first_item(collection: dict | None) -> dict | None:
    if not isinstance(collection, dict):
        return None
    items = collection.get("Items") or []
    return items[0] if items else None


def _contact_by_type(contacts: dict | None, type_xref: str) -> str | None:
    if not isinstance(contacts, dict):
        return None
    for item in contacts.get("Items") or []:
        ctype = item.get("ContactInformationType") or {}
        if ctype.get("XRefCode") == type_xref:
            return item.get("ContactInformation")
    return None


def flatten_employee(emp: dict[str, Any]) -> dict[str, Any]:
    """Flat row — matches DAYFORCE_API_GUIDE.md Excel column mapping."""
    wa = _first_item(emp.get("WorkAssignments"))
    es = _first_item(emp.get("EmploymentStatuses"))
    et = _first_item(emp.get("EmploymentTypes"))
    ou = _first_item(emp.get("OrgUnitInfos"))
    em = _first_item(emp.get("EmployeeManagers"))
    ewm = _first_item(emp.get("EmployeeWorkAssignmentManagers"))
    addr = _first_item(emp.get("Addresses"))
    ec = _first_item(emp.get("EmergencyContacts"))
    ms = _first_item(emp.get("MaritalStatuses"))
    eth = _first_item(emp.get("Ethnicities"))
    role = _first_item(emp.get("Roles"))
    skill = _first_item(emp.get("Skills"))
    comp = _first_item(emp.get("CompensationSummary"))
    dd = _first_item(emp.get("DirectDeposits"))
    fed = _first_item(emp.get("USFederalTaxes"))
    st = _first_item(emp.get("USStateTaxes"))
    tax = _first_item(emp.get("USTaxStatuses"))
    loc = _first_item(emp.get("Locations"))

    culture = emp.get("Culture") or {}

    return {
        # Master
        "XRefCode": emp.get("XRefCode"),
        "EmployeeNumber": emp.get("EmployeeNumber"),
        "FirstName": emp.get("FirstName"),
        "MiddleName": emp.get("MiddleName"),
        "LastName": emp.get("LastName"),
        "DisplayName": emp.get("DisplayName"),
        "LoginId": emp.get("LoginId"),
        "Email": emp.get("Email"),
        "ContactEmail": _contact_by_type(emp.get("Contacts"), "EMAIL"),
        "HomePhone": emp.get("HomePhone"),
        "MobilePhone": emp.get("MobilePhone"),
        "ContactMobile": _contact_by_type(emp.get("Contacts"), "MOBILE"),
        "Gender": emp.get("Gender"),
        "BirthDate": emp.get("BirthDate"),
        "HireDate": emp.get("HireDate"),
        "OriginalHireDate": emp.get("OriginalHireDate"),
        "StartDate": emp.get("StartDate"),
        "PreStartDate": emp.get("PreStartDate"),
        "TerminationDate": emp.get("TerminationDate"),
        "SocialSecurityNumber": emp.get("SocialSecurityNumber"),
        "PayrollKey": emp.get("PayrollKey"),
        "LastUpdated": emp.get("LastUpdated"),
        "Culture": culture.get("XRefCode"),
        "BioExempt": emp.get("BioExempt"),
        "PhotoExempt": emp.get("PhotoExempt"),
        "RequiresExitInterview": emp.get("RequiresExitInterview"),
        # Employment status / type
        "EmploymentStatus": _ref(es, "EmploymentStatus"),
        "EmploymentStatusName": _ref(es, "EmploymentStatus", field="ShortName"),
        "EmploymentStatusEffectiveStart": es.get("EffectiveStart") if es else None,
        "EmploymentStatusEffectiveEnd": es.get("EffectiveEnd") if es else None,
        "EmploymentType": _ref(et, "EmploymentType"),
        "EmploymentTypeName": _ref(et, "EmploymentType", field="ShortName"),
        # Work assignment
        "DepartmentCode": _ref(wa, "Department"),
        "Department": _ref(wa, "Department", field="ShortName"),
        "JobCode": _ref(wa, "Job"),
        "Job": _ref(wa, "Job", field="ShortName"),
        "PositionCode": _ref(wa, "Position"),
        "Position": _ref(wa, "Position", field="ShortName"),
        "LocationCode": _ref(wa, "Location"),
        "Location": _ref(wa, "Location", field="ShortName"),
        "PayGroupCode": _ref(wa, "PayGroup"),
        "PayGroup": _ref(wa, "PayGroup", field="ShortName"),
        "IsPrimaryAssignment": wa.get("IsPrimary") if wa else None,
        "WorkAssignmentEffectiveStart": wa.get("EffectiveStart") if wa else None,
        # Org unit
        "OrgUnitCode": _ref(ou, "OrgUnit"),
        "OrgUnit": _ref(ou, "OrgUnit", field="ShortName"),
        "OrgUnitLongName": _ref(ou, "OrgUnit", field="LongName"),
        # Managers
        "ManagerXRefCode": _ref(em, "Manager"),
        "ManagerDisplayName": _ref(em, "Manager", field="DisplayName"),
        "WorkAssignmentManagerXRefCode": _ref(ewm, "Manager"),
        "WorkAssignmentManagerDisplayName": _ref(ewm, "Manager", field="DisplayName"),
        # Address
        "Address1": addr.get("Address1") if addr else None,
        "City": addr.get("City") if addr else None,
        "State": _ref(addr, "State") if addr else None,
        "PostalCode": addr.get("PostalCode") if addr else None,
        "Country": _ref(addr, "Country") if addr else None,
        "AddressType": _ref(addr, "AddressType") if addr else None,
        "AddressEffectiveStart": addr.get("EffectiveStart") if addr else None,
        # Emergency contact
        "EmergencyContactFirstName": ec.get("FirstName") if ec else None,
        "EmergencyContactLastName": ec.get("LastName") if ec else None,
        "EmergencyContactPhone": ec.get("HomePhone") if ec else None,
        "EmergencyContactRelationship": _ref(ec, "Relationship", field="ShortName") if ec else None,
        # Demographics
        "MaritalStatus": _ref(ms, "MaritalStatus"),
        "Ethnicity": _ref(eth, "Ethnicity"),
        "Role": _ref(role, "Role", field="ShortName"),
        "Skill": _ref(skill, "Skill", field="ShortName"),
        "SkillProficiency": _ref(skill, "ProficiencyLevel", field="ShortName"),
        # Compensation
        "BaseRate": comp.get("BaseRate") if comp else None,
        "Currency": _ref(comp, "Currency") if comp else None,
        # Direct deposit
        "BankName": dd.get("BankName") if dd else None,
        "AccountNumber": dd.get("AccountNumber") if dd else None,
        "RoutingNumber": dd.get("RoutingNumber") if dd else None,
        "DepositPercentage": dd.get("DepositPercentage") if dd else None,
        # US taxes
        "FederalFilingStatus": _ref(fed, "FederalFilingStatus"),
        "FederalExemptions": fed.get("FederalExemptions") if fed else None,
        "StateTaxState": _ref(st, "State"),
        "StateFilingStatus": _ref(st, "StateFilingStatus"),
        "TaxStatus": _ref(tax, "TaxStatus"),
        # Employee location assignment
        "EmployeeLocationCode": _ref(loc, "Location"),
        "EmployeeLocation": _ref(loc, "Location", field="ShortName"),
    }


def flatten_org_item(resource: str, item: dict[str, Any]) -> dict[str, Any]:
    """Flatten org reference record for tabular output."""
    row: dict[str, Any] = {
        "Resource": resource,
        "XRefCode": item.get("XRefCode"),
        "ShortName": item.get("ShortName"),
        "LongName": item.get("LongName"),
    }
    if resource == "Positions":
        row["JobCode"] = _ref(item, "Job")
    if resource == "Locations" and isinstance(item.get("Address"), dict):
        addr = item["Address"]
        row["Address1"] = addr.get("Address1")
        row["City"] = addr.get("City")
        row["State"] = _ref(addr, "State")
        row["PostalCode"] = addr.get("PostalCode")
        row["Country"] = _ref(addr, "Country")
    if resource == "OrgUnits":
        parents = (item.get("OrgUnitParents") or {}).get("Items") or []
        if parents:
            row["ParentOrgUnitCode"] = _ref(parents[0], "ParentOrgUnit")
            row["ParentOrgUnit"] = _ref(parents[0], "ParentOrgUnit", field="ShortName")
        legal = (item.get("OrgUnitLegalEntities") or {}).get("Items") or []
        if legal:
            row["LegalEntityCode"] = _ref(legal[0], "LegalEntity")
            row["LegalEntity"] = _ref(legal[0], "LegalEntity", field="ShortName")
    return row

# COMMAND ----------


class DayforceClient:
    """HTTP client for Dayforce REST API v1 (mock or production)."""

    def __init__(
        self,
        base_url: str,
        client_name: str,
        *,
        access_token: str = "",
        timeout: int = 60,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.client_name = client_name
        self.timeout = timeout
        self.session = requests.Session()
        if access_token:
            self.session.headers["Authorization"] = f"Bearer {access_token}"
        self.session.headers["Accept"] = "application/json"

    @property
    def api_root(self) -> str:
        return f"{self.base_url}/api/{self.client_name}/v1"

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = path if path.startswith("http") else f"{self.api_root}/{path.lstrip('/')}"
        resp = self.session.get(url, params=params or {}, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def fetch_paginated(self, path: str, params: dict[str, Any] | None = None) -> list[Any]:
        params = dict(params or {})
        all_rows: list[Any] = []
        while True:
            payload = self.get(path, params)
            all_rows.extend(payload.get("Data") or [])
            paging = payload.get("Paging") or {}
            next_url = paging.get("Next") or ""
            if not next_url:
                break
            qs = parse_qs(urlparse(next_url).query)
            if "cursor" not in qs:
                break
            params["cursor"] = qs["cursor"][0]
            if "pageSize" in qs:
                params["pageSize"] = qs["pageSize"][0]
            time.sleep(0.05)
        return all_rows

    def list_employee_xref_codes(self, filters: dict[str, Any] | None = None) -> list[str]:
        rows = self.fetch_paginated("Employees", filters)
        return [row["XRefCode"] for row in rows if row.get("XRefCode")]

    def get_employee_detail(self, xref_code: str, expand: str = "") -> dict[str, Any]:
        params: dict[str, str] = {}
        if expand:
            params["expand"] = expand
        payload = self.get(f"Employees/{xref_code}", params)
        return payload["Data"]

    def get_org_resource(self, resource: str, *, expand: bool = True) -> list[dict[str, Any]]:
        params = {"expand": "1"} if expand else {}
        return self.fetch_paginated(resource, params)

    def fetch_all_employees(
        self,
        filters: dict[str, Any] | None = None,
        expand: str = EMPLOYEE_EXPAND,
    ) -> list[dict[str, Any]]:
        xref_codes = self.list_employee_xref_codes(filters)
        employees: list[dict[str, Any]] = []
        for i, xref in enumerate(xref_codes, 1):
            employees.append(self.get_employee_detail(xref, expand=expand))
            if i % 10 == 0:
                print(f"  Fetched {i}/{len(xref_codes)} employees...")
            time.sleep(0.02)
        return employees

    def fetch_all_org_seed_data(self) -> dict[str, list[dict[str, Any]]]:
        return {name: self.get_org_resource(name, expand=True) for name in ORG_RESOURCES}

# COMMAND ----------


def load_local_seed_data(seed_dir: str | Path) -> dict[str, Any]:
    """
    Load all ixora seed JSON files directly (no HTTP).
    Expects: employees.json, departments.json, jobs.json, positions.json,
             orgunits.json, locations.json, paygroups.json
    """
    root = Path(seed_dir)
    mapping = {
        "employees": "employees.json",
        "Departments": "departments.json",
        "Jobs": "jobs.json",
        "Positions": "positions.json",
        "OrgUnits": "orgunits.json",
        "Locations": "locations.json",
        "PayGroups": "paygroups.json",
    }
    loaded: dict[str, Any] = {}
    for key, filename in mapping.items():
        path = root / filename
        if not path.exists():
            raise FileNotFoundError(f"Seed file not found: {path}")
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        if key == "employees":
            loaded[key] = data.get("employees") or []
        else:
            loaded[key] = data.get("items") or []
    return loaded

# COMMAND ----------


def run_extract(
    data_source: str = DATA_SOURCE,
    mock_base_url: str = MOCK_BASE_URL,
    dayforce_base_url: str = DAYFORCE_BASE_URL,
    client_name: str = CLIENT_NAME,
    access_token: str = DAYFORCE_ACCESS_TOKEN,
    local_seed_dir: str = LOCAL_SEED_DIR,
    employee_filters: dict[str, Any] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """
    Full extract: employees (flat + raw) and all org seed tables.

    Returns dict with keys:
      employees_flat, employees_raw,
      Departments, Jobs, Positions, OrgUnits, Locations, PayGroups,
      org_reference_flat (all org tables stacked with Resource column)
    """
    employee_filters = employee_filters or {}

    if data_source == "local_seed":
        print(f"Loading seed data from {local_seed_dir}...")
        seed = load_local_seed_data(local_seed_dir)
        employees_raw = seed["employees"]
        org_tables = {k: seed[k] for k in ORG_RESOURCES}
    else:
        base = mock_base_url if data_source == "mock" else dayforce_base_url
        token = "" if data_source == "mock" else access_token
        if data_source == "dayforce" and not token:
            raise ValueError("DAYFORCE_ACCESS_TOKEN is required when DATA_SOURCE='dayforce'")

        print(f"Connecting to {base} (client={client_name})...")
        client = DayforceClient(base, client_name, access_token=token)

        print("Step 1: List employee XRefCodes...")
        employees_raw = client.fetch_all_employees(employee_filters, expand=EMPLOYEE_EXPAND)
        print(f"  Got {len(employees_raw)} employees")

        print("Step 2: Fetch org reference (seed) data...")
        org_tables = client.fetch_all_org_seed_data()
        for name, rows in org_tables.items():
            print(f"  {name}: {len(rows)} records")

    employees_flat = [flatten_employee(emp) for emp in employees_raw]

    org_reference_flat: list[dict[str, Any]] = []
    for resource, items in org_tables.items():
        for item in items:
            org_reference_flat.append(flatten_org_item(resource, item))

    return {
        "employees_flat": employees_flat,
        "employees_raw": employees_raw,
        "org_reference_flat": org_reference_flat,
        **org_tables,
    }

# COMMAND ----------


def to_spark_and_pandas(tables: dict[str, list[dict[str, Any]]]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Convert table dicts to pandas and Spark DataFrames (Fabric / Databricks)."""
    import pandas as pd

    pandas_dfs = {name: pd.DataFrame(rows) for name, rows in tables.items()}
    spark_dfs: dict[str, Any] = {}

    try:
        from pyspark.sql import SparkSession

        spark = SparkSession.builder.getOrCreate()
        for name, pdf in pandas_dfs.items():
            spark_dfs[name] = spark.createDataFrame(pdf) if len(pdf) else spark.createDataFrame([], pdf.columns.tolist())
        print("Spark DataFrames created.")
    except Exception as exc:
        print(f"Spark not available ({exc}); pandas DataFrames only.")

    return spark_dfs, pandas_dfs

# COMMAND ----------

# --- RUN EXTRACT ---

tables = run_extract(employee_filters=EMPLOYEE_FILTERS)

spark_dfs, pandas_dfs = to_spark_and_pandas(tables)

# Primary output — flat employee table (Excel shape)
df_employees = spark_dfs.get("employees_flat") or pandas_dfs["employees_flat"]
display(df_employees)  # noqa: F821 — Fabric / Databricks built-in

# COMMAND ----------

# Org seed / reference tables
for name in ORG_RESOURCES:
    df = spark_dfs.get(name) or pandas_dfs.get(name)
    print(f"\n=== {name} ({len(pandas_dfs[name])} rows) ===")
    display(df)  # noqa: F821

# COMMAND ----------

# Combined org reference (single table with Resource column)
df_org_all = spark_dfs.get("org_reference_flat") or pandas_dfs["org_reference_flat"]
display(df_org_all)  # noqa: F821

# COMMAND ----------

# Summary
print("Extract complete.")
print(f"  Employees (flat):     {len(pandas_dfs['employees_flat'])}")
print(f"  Employees (raw JSON): {len(pandas_dfs['employees_raw'])}")
for name in ORG_RESOURCES:
    print(f"  {name:12} {len(pandas_dfs[name])}")

# COMMAND ----------

# Optional: save to Lakehouse Delta tables (uncomment in Fabric)
# for name, sdf in spark_dfs.items():
#     sdf.write.format("delta").mode("overwrite").saveAsTable(f"dayforce_{name}")
