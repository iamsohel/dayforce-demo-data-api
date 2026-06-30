# Fabric Notebook — Dayforce HR Extract

Use `dayforce_hr_extract.py` in a **Microsoft Fabric** (or Databricks) notebook to pull all employee HR data and org reference data into tables.

---

## What it does

1. **Lists all employees** — `GET /api/{client}/v1/Employees` → gets every `XRefCode`
2. **Fetches each employee’s full record** — `GET /api/{client}/v1/Employees/{XRefCode}`
3. **Fetches all org seed data** — Departments, Jobs, Positions, OrgUnits, Locations, PayGroups
4. **Flattens** nested JSON into Excel-style rows (80 columns)
5. **Outputs** Spark DataFrames (or pandas) ready to `display()` or save to a Lakehouse

---

## Data sources

Set `DATA_SOURCE` at the top of the notebook:

| Value | When to use |
|-------|-------------|
| `mock` | Now — reads from your local `dayforce-demo-api` server |
| `local_seed` | No HTTP — reads JSON files from `data/ixora/` |
| `dayforce` | Later — real Dayforce API with a Bearer token |

---

## Quick start (mock API)

**1. Start the mock server on your machine:**

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8003
```

**2. In Fabric notebook, set config:**

```python
DATA_SOURCE = "mock"
MOCK_BASE_URL = "http://YOUR_MACHINE_IP:8003"  # not localhost — Fabric can't reach your PC's localhost
CLIENT_NAME = "ixora"
```

**3. Import and run the notebook** (all cells).

---

## Quick start (seed files, no server)

**1. Upload these files to Fabric Lakehouse Files:**

```
data/ixora/employees.json
data/ixora/departments.json
data/ixora/jobs.json
data/ixora/positions.json
data/ixora/orgunits.json
data/ixora/locations.json
data/ixora/paygroups.json
```

**2. Set config:**

```python
DATA_SOURCE = "local_seed"
LOCAL_SEED_DIR = "/lakehouse/default/Files/ixora"  # your upload path
```

**3. Run all cells.**

---

## Switch to real Dayforce later

```python
DATA_SOURCE = "dayforce"
DAYFORCE_BASE_URL = "https://www.dayforcehcm.com"
DAYFORCE_ACCESS_TOKEN = "<your-bearer-token>"
CLIENT_NAME = "your_client_name"
```

---

## Output tables

| Table | Description |
|-------|-------------|
| `employees_flat` | One row per employee, 80 flat columns (Excel shape) |
| `employees_raw` | Full nested JSON per employee |
| `Departments` | 5 departments |
| `Jobs` | 6 jobs |
| `Positions` | 7 positions |
| `OrgUnits` | 4 org units |
| `Locations` | 3 locations |
| `PayGroups` | 2 pay groups |
| `org_reference_flat` | All org tables combined |

---

## Optional filters

Uncomment in `EMPLOYEE_FILTERS` to limit which employees are fetched:

```python
EMPLOYEE_FILTERS = {
    "EmploymentStatusXRefCode": "ACTIVE",
    "FilterHireStartDate": "2024-01-01",
}
```

---

## Save to Lakehouse (optional)

Uncomment at the bottom of the notebook:

```python
for name, sdf in spark_dfs.items():
    sdf.write.format("delta").mode("overwrite").saveAsTable(f"dayforce_{name}")
```

---

## Test locally before Fabric

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8003
uv run python scripts/test_fabric_extract.py
```

---

## Files

| File | Purpose |
|------|---------|
| `fabric/dayforce_hr_extract.py` | Main notebook script |
| `data/ixora/*.json` | Seed / mock data |
| `scripts/test_fabric_extract.py` | Local test runner |
| `DAYFORCE_API_GUIDE.md` | Full Dayforce API reference |
