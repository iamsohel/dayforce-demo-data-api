"""Quick test for fabric/dayforce_hr_extract.py"""
import importlib.util
import sys
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "fabric" / "dayforce_hr_extract.py"
source = path.read_text(encoding="utf-8")
# Strip notebook markers and stop before RUN EXTRACT
source = source.split("# --- RUN EXTRACT ---")[0]
source = "\n".join(
    line for line in source.splitlines()
    if not line.startswith("# MAGIC") and line.strip() != "# Databricks notebook source"
)
ns: dict = {}
exec(compile(source, str(path), "exec"), ns)

run_extract = ns["run_extract"]

tables = run_extract(data_source="mock", mock_base_url="http://127.0.0.1:8003")
print("mock employees_flat:", len(tables["employees_flat"]))
print("mock Departments:", len(tables["Departments"]))
print("columns:", len(tables["employees_flat"][0]))

tables2 = run_extract(data_source="local_seed", local_seed_dir=str(Path(__file__).parent.parent / "data" / "ixora"))
print("local_seed employees_flat:", len(tables2["employees_flat"]))
print("OK")
