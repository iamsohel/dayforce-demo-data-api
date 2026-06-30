from fastapi import FastAPI

from app.routers import employees, org

app = FastAPI(
    title="Dayforce Demo API",
    description="Read-only mock of the Dayforce REST API (v1) backed by JSON files.",
    version="0.1.0",
)

app.include_router(employees.router)
app.include_router(org.router)


@app.get("/")
def root():
    return {
        "service": "Dayforce Demo API",
        "client": "ixora",
        "base_path": "/api/ixora/v1",
        "docs": "/docs",
    }
