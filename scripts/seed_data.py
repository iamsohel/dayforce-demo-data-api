"""Generate mock Dayforce data for the ixora client."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "ixora"

DEPARTMENTS = [
    {"XRefCode": "DEPT-HR", "ShortName": "Human Resources", "LongName": "Human Resources Department"},
    {"XRefCode": "DEPT-ENG", "ShortName": "Engineering", "LongName": "Engineering Department"},
    {"XRefCode": "DEPT-FIN", "ShortName": "Finance", "LongName": "Finance Department"},
    {"XRefCode": "DEPT-OPS", "ShortName": "Operations", "LongName": "Operations Department"},
    {"XRefCode": "DEPT-MKT", "ShortName": "Marketing", "LongName": "Marketing Department"},
]

JOBS = [
    {"XRefCode": "JOB-SE", "ShortName": "Software Engineer", "LongName": "Software Engineer"},
    {"XRefCode": "JOB-HRM", "ShortName": "HR Manager", "LongName": "Human Resources Manager"},
    {"XRefCode": "JOB-ACC", "ShortName": "Accountant", "LongName": "Staff Accountant"},
    {"XRefCode": "JOB-OPS", "ShortName": "Operations Lead", "LongName": "Operations Team Lead"},
    {"XRefCode": "JOB-MKT", "ShortName": "Marketing Specialist", "LongName": "Marketing Specialist"},
    {"XRefCode": "JOB-DIR", "ShortName": "Director", "LongName": "Department Director"},
]

POSITIONS = [
    {"XRefCode": "POS-SE1", "ShortName": "SE I", "LongName": "Software Engineer I", "Job": {"XRefCode": "JOB-SE"}},
    {"XRefCode": "POS-SE2", "ShortName": "SE II", "LongName": "Software Engineer II", "Job": {"XRefCode": "JOB-SE"}},
    {"XRefCode": "POS-HRM", "ShortName": "HR Mgr", "LongName": "HR Manager", "Job": {"XRefCode": "JOB-HRM"}},
    {"XRefCode": "POS-ACC", "ShortName": "Accountant", "LongName": "Staff Accountant", "Job": {"XRefCode": "JOB-ACC"}},
    {"XRefCode": "POS-OPS", "ShortName": "Ops Lead", "LongName": "Operations Lead", "Job": {"XRefCode": "JOB-OPS"}},
    {"XRefCode": "POS-MKT", "ShortName": "Mkt Spec", "LongName": "Marketing Specialist", "Job": {"XRefCode": "JOB-MKT"}},
    {"XRefCode": "POS-DIR", "ShortName": "Director", "LongName": "Director", "Job": {"XRefCode": "JOB-DIR"}},
]

ORG_UNITS = [
    {
        "XRefCode": "OU-HQ",
        "ShortName": "Ixora HQ",
        "LongName": "Ixora Headquarters",
        "OrgUnitParents": {"Items": []},
        "OrgUnitLegalEntities": {
            "Items": [
                {
                    "LegalEntity": {"XRefCode": "LE-US", "ShortName": "Ixora US", "LongName": "Ixora Inc. USA"},
                    "EffectiveStart": "2020-01-01T00:00:00",
                }
            ]
        },
    },
    {
        "XRefCode": "OU-ENG",
        "ShortName": "Engineering",
        "LongName": "Engineering Division",
        "OrgUnitParents": {
            "Items": [
                {
                    "ParentOrgUnit": {"XRefCode": "OU-HQ", "ShortName": "Ixora HQ", "LongName": "Ixora Headquarters"},
                    "EffectiveStart": "2020-01-01T00:00:00",
                }
            ]
        },
    },
    {
        "XRefCode": "OU-HR",
        "ShortName": "HR",
        "LongName": "Human Resources Division",
        "OrgUnitParents": {
            "Items": [
                {
                    "ParentOrgUnit": {"XRefCode": "OU-HQ", "ShortName": "Ixora HQ", "LongName": "Ixora Headquarters"},
                    "EffectiveStart": "2020-01-01T00:00:00",
                }
            ]
        },
    },
    {
        "XRefCode": "OU-FIN",
        "ShortName": "Finance",
        "LongName": "Finance Division",
        "OrgUnitParents": {
            "Items": [
                {
                    "ParentOrgUnit": {"XRefCode": "OU-HQ", "ShortName": "Ixora HQ", "LongName": "Ixora Headquarters"},
                    "EffectiveStart": "2020-01-01T00:00:00",
                }
            ]
        },
    },
]

LOCATIONS = [
    {
        "XRefCode": "LOC-NYC",
        "ShortName": "New York",
        "LongName": "Ixora New York Office",
        "Address": {
            "Address1": "100 Broadway",
            "City": "New York",
            "State": {"XRefCode": "NY", "ShortName": "NY"},
            "PostalCode": "10005",
            "Country": {"XRefCode": "US", "ShortName": "United States"},
        },
    },
    {
        "XRefCode": "LOC-SF",
        "ShortName": "San Francisco",
        "LongName": "Ixora San Francisco Office",
        "Address": {
            "Address1": "500 Market St",
            "City": "San Francisco",
            "State": {"XRefCode": "CA", "ShortName": "CA"},
            "PostalCode": "94105",
            "Country": {"XRefCode": "US", "ShortName": "United States"},
        },
    },
    {
        "XRefCode": "LOC-REMOTE",
        "ShortName": "Remote",
        "LongName": "Remote Work Location",
    },
]

PAY_GROUPS = [
    {"XRefCode": "PG-BIWEEKLY", "ShortName": "Bi-Weekly", "LongName": "Bi-Weekly Pay Group"},
    {"XRefCode": "PG-MONTHLY", "ShortName": "Monthly", "LongName": "Monthly Pay Group"},
]

NAMES = [
    ("Jane", "Marie", "Doe"),
    ("John", "Robert", "Smith"),
    ("Emily", "Anne", "Johnson"),
    ("Michael", "James", "Williams"),
    ("Sarah", "Elizabeth", "Brown"),
    ("David", "Lee", "Jones"),
    ("Jessica", "Lynn", "Garcia"),
    ("Christopher", "Paul", "Miller"),
    ("Amanda", "Rose", "Davis"),
    ("Daniel", "Thomas", "Rodriguez"),
    ("Ashley", "Nicole", "Martinez"),
    ("Matthew", "Scott", "Hernandez"),
    ("Stephanie", "Kay", "Lopez"),
    ("Andrew", "Mark", "Gonzalez"),
    ("Nicole", "Renee", "Wilson"),
    ("Joshua", "Allen", "Anderson"),
    ("Melissa", "Joy", "Thomas"),
    ("Ryan", "Patrick", "Taylor"),
    ("Laura", "Michelle", "Moore"),
    ("Kevin", "Brian", "Jackson"),
    ("Rachel", "Ann", "Martin"),
    ("Brian", "Edward", "Lee"),
    ("Kimberly", "Sue", "Perez"),
    ("Jason", "William", "Thompson"),
    ("Angela", "Diane", "White"),
]

DEPT_CYCLE = ["DEPT-ENG", "DEPT-HR", "DEPT-FIN", "DEPT-OPS", "DEPT-MKT"]
POS_CYCLE = ["POS-SE1", "POS-SE2", "POS-HRM", "POS-ACC", "POS-OPS", "POS-MKT", "POS-DIR"]
OU_CYCLE = ["OU-ENG", "OU-HR", "OU-FIN", "OU-HQ", "OU-HQ"]
LOC_CYCLE = ["LOC-NYC", "LOC-SF", "LOC-REMOTE"]
PG_CYCLE = ["PG-BIWEEKLY", "PG-BIWEEKLY", "PG-MONTHLY"]


def dt(days_ago: int) -> str:
    return (datetime(2026, 6, 24) - timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S")


def hr_collection(items: list) -> dict:
    return {"DateInsertBehavior": "None", "Items": items}


def build_employee(index: int) -> dict:
    first, middle, last = NAMES[index]
    xref = f"EMP{index + 1:03d}"
    emp_num = f"IX{10000 + index}"
    dept = DEPARTMENTS[index % len(DEPARTMENTS)]
    position = POSITIONS[index % len(POSITIONS)]
    job = JOBS[index % len(JOBS)]
    org_unit = ORG_UNITS[index % len(ORG_UNITS)]
    location = LOCATIONS[index % len(LOCATIONS)]
    pay_group = PAY_GROUPS[index % len(PAY_GROUPS)]
    hire_days_ago = 30 + (index * 45)
    is_terminated = index in {22, 23}
    is_inactive = index == 24

    if is_terminated:
        status_xref = "TERMINATED"
        status_name = "Terminated"
        term_date = dt(hire_days_ago - 30)
    elif is_inactive:
        status_xref = "INACTIVE"
        status_name = "Inactive"
        term_date = None
    else:
        status_xref = "ACTIVE"
        status_name = "Active"
        term_date = None

    manager_xref = f"EMP{(index % 7) + 1:03d}" if index > 6 else None

    employee = {
        "XRefCode": xref,
        "EmployeeNumber": emp_num,
        "FirstName": first,
        "MiddleName": middle,
        "LastName": last,
        "DisplayName": f"{first} {middle} {last}",
        "LoginId": f"{first.lower()}.{last.lower()}",
        "Gender": "F" if index % 2 == 0 else "M",
        "BirthDate": dt(365 * (30 + index)),
        "HireDate": dt(hire_days_ago),
        "OriginalHireDate": dt(hire_days_ago),
        "StartDate": dt(hire_days_ago),
        "PreStartDate": dt(hire_days_ago + 5),
        "TerminationDate": term_date,
        "HomePhone": f"555-{100 + index:03d}-{2000 + index:04d}",
        "MobilePhone": f"555-{200 + index:03d}-{3000 + index:04d}",
        "Email": f"{first.lower()}.{last.lower()}@ixora.com",
        "SocialSecurityNumber": f"12345{index:04d}",
        "BioExempt": False,
        "PhotoExempt": False,
        "RequiresExitInterview": is_terminated,
        "FirstTimeAccessEmailSentCount": 1,
        "FirstTimeAccessVerificationAttempts": 0,
        "SendFirstTimeAccessEmail": False,
        "PayrollKey": f"PAY_{xref}",
        "LastUpdated": dt(index * 3),
        "Culture": {"XRefCode": "en-US", "ShortName": "English (US)", "LongName": "English (US)"},
        "_entityUpdates": {
            "EmploymentStatuses": dt(index * 3),
            "WorkAssignments": dt(index * 3 + 1),
            "Addresses": dt(index * 3 + 2),
            "Contacts": dt(index * 5),
        },
        "Addresses": hr_collection(
            [
                {
                    "Address1": f"{100 + index} Main Street",
                    "City": "New York" if index % 2 == 0 else "San Francisco",
                    "State": {"XRefCode": "NY" if index % 2 == 0 else "CA", "ShortName": "NY" if index % 2 == 0 else "CA"},
                    "PostalCode": f"1000{index % 10}",
                    "Country": {"XRefCode": "US", "ShortName": "United States"},
                    "AddressType": {"XRefCode": "HOME", "ShortName": "Home"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "Contacts": hr_collection(
            [
                {
                    "ContactInformationType": {"XRefCode": "EMAIL", "ShortName": "Email"},
                    "ContactInformation": f"{first.lower()}.{last.lower()}@ixora.com",
                    "EffectiveStart": dt(hire_days_ago),
                },
                {
                    "ContactInformationType": {"XRefCode": "MOBILE", "ShortName": "Mobile"},
                    "ContactInformation": f"555-{200 + index:03d}-{3000 + index:04d}",
                    "EffectiveStart": dt(hire_days_ago),
                },
            ]
        ),
        "EmergencyContacts": hr_collection(
            [
                {
                    "FirstName": "Emergency",
                    "LastName": f"Contact{index}",
                    "Relationship": {"XRefCode": "SPOUSE", "ShortName": "Spouse"},
                    "HomePhone": f"555-999-{index:04d}",
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "EmploymentStatuses": hr_collection(
            [
                {
                    "EmploymentStatus": {"XRefCode": status_xref, "ShortName": status_name},
                    "EffectiveStart": dt(hire_days_ago),
                    "EffectiveEnd": term_date,
                }
            ]
        ),
        "EmploymentTypes": hr_collection(
            [
                {
                    "EmploymentType": {"XRefCode": "REGULAR", "ShortName": "Regular"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "WorkAssignments": hr_collection(
            [
                {
                    "Position": {"XRefCode": position["XRefCode"], "ShortName": position["ShortName"]},
                    "Job": {"XRefCode": job["XRefCode"], "ShortName": job["ShortName"]},
                    "Department": {"XRefCode": dept["XRefCode"], "ShortName": dept["ShortName"]},
                    "Location": {"XRefCode": location["XRefCode"], "ShortName": location["ShortName"]},
                    "PayGroup": {"XRefCode": pay_group["XRefCode"], "ShortName": pay_group["ShortName"]},
                    "IsPrimary": True,
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "OrgUnitInfos": hr_collection(
            [
                {
                    "OrgUnit": {
                        "XRefCode": org_unit["XRefCode"],
                        "ShortName": org_unit["ShortName"],
                        "LongName": org_unit["LongName"],
                    },
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "EmployeeManagers": hr_collection(
            [
                {
                    "Manager": {"XRefCode": manager_xref, "DisplayName": f"Manager {manager_xref}"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
            if manager_xref
            else []
        ),
        "EmployeeWorkAssignmentManagers": hr_collection(
            [
                {
                    "Manager": {"XRefCode": manager_xref, "DisplayName": f"Manager {manager_xref}"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
            if manager_xref
            else []
        ),
        "Roles": hr_collection(
            [
                {
                    "Role": {"XRefCode": "EMPLOYEE", "ShortName": "Employee"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "Skills": hr_collection(
            [
                {
                    "Skill": {"XRefCode": "PYTHON", "ShortName": "Python"},
                    "ProficiencyLevel": {"XRefCode": "INTERMEDIATE", "ShortName": "Intermediate"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "MaritalStatuses": hr_collection(
            [
                {
                    "MaritalStatus": {"XRefCode": "SINGLE" if index % 3 else "MARRIED", "ShortName": "Single" if index % 3 else "Married"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "Ethnicities": hr_collection(
            [
                {
                    "Ethnicity": {"XRefCode": "NOT_SPECIFIED", "ShortName": "Not Specified"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "DirectDeposits": hr_collection(
            [
                {
                    "BankName": "Ixora Bank",
                    "AccountNumber": f"****{index:04d}",
                    "RoutingNumber": "021000021",
                    "DepositPercentage": 100.0,
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "USFederalTaxes": hr_collection(
            [
                {
                    "FederalFilingStatus": {"XRefCode": "SINGLE", "ShortName": "Single"},
                    "FederalExemptions": 1,
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "USStateTaxes": hr_collection(
            [
                {
                    "State": {"XRefCode": "NY" if index % 2 == 0 else "CA", "ShortName": "NY" if index % 2 == 0 else "CA"},
                    "StateFilingStatus": {"XRefCode": "SINGLE", "ShortName": "Single"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "USTaxStatuses": hr_collection(
            [
                {
                    "TaxStatus": {"XRefCode": "SINGLE", "ShortName": "Single"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "Locations": hr_collection(
            [
                {
                    "Location": {"XRefCode": location["XRefCode"], "ShortName": location["ShortName"]},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "CompensationSummary": hr_collection(
            [
                {
                    "BaseRate": 75000 + (index * 2500),
                    "Currency": {"XRefCode": "USD", "ShortName": "US Dollar"},
                    "EffectiveStart": dt(hire_days_ago),
                }
            ]
        ),
        "PayGradeRates": hr_collection([]),
        "PerformanceRatings": hr_collection([]),
        "TrainingPrograms": hr_collection([]),
        "Courses": hr_collection([]),
        "HRIncidents": hr_collection([]),
        "UnionMemberships": hr_collection([]),
        "WorkContracts": hr_collection([]),
        "OnboardingPolicies": hr_collection([]),
        "AuthorizationAssignments": hr_collection([]),
        "ClockDeviceGroups": hr_collection([]),
        "DocumentManagementSecurityGroups": hr_collection([]),
        "EmployeePayAdjustCodeGroups": hr_collection([]),
        "UserPayAdjustCodeGroups": hr_collection([]),
        "EmployeeProperties": hr_collection([]),
        "EmployeePronouns": hr_collection([]),
        "EmploymentAgreements": hr_collection([]),
        "HealthWellnessDetails": hr_collection([]),
        "HighlyCompensatedEmployees": hr_collection([]),
        "LaborDefaults": hr_collection([]),
        "EIRates": hr_collection([]),
        "GLSplit": hr_collection([]),
        "SSOAccounts": hr_collection([]),
        "CANFederalTaxes": hr_collection([]),
        "CANStateTaxes": hr_collection([]),
        "CANTaxStatuses": hr_collection([]),
    }
    return employee


def write_json(name: str, payload: dict | list) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / name
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def main() -> None:
    employees = [build_employee(i) for i in range(25)]
    write_json("employees.json", {"employees": employees})
    write_json("departments.json", {"items": DEPARTMENTS})
    write_json("jobs.json", {"items": JOBS})
    write_json("positions.json", {"items": POSITIONS})
    write_json("orgunits.json", {"items": ORG_UNITS})
    write_json("locations.json", {"items": LOCATIONS})
    write_json("paygroups.json", {"items": PAY_GROUPS})
    print(f"Generated mock data in {DATA_DIR}")


if __name__ == "__main__":
    main()
