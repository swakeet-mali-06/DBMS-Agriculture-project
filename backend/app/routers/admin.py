"""
Admin/Database inspection API routes
Provides overview counts, schema information, and generic data browsing
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import text, inspect
from typing import Dict, Any, List
from ..db import get_db, engine
import csv
import io
import json

router = APIRouter(prefix="/api/admin/db", tags=["admin-db"])


@router.get("/overview")
def db_overview(db: Session = Depends(get_db)) -> Dict[str, Any]:
    counts = {}
    for table in [
        "farmer", "soildata", "cropinfo", "fertilizer", "croprecommendation", "logtable",
        "cropvariety", "weatherstation", "weathernorms", "cropdataset"
    ]:
        try:
            result = db.execute(text(f"SELECT COUNT(*) AS c FROM {table}"))
            counts[table] = int(result.scalar() or 0)
        except Exception:
            counts[table] = 0
    return {
        "database": str(engine.url),
        "tables": counts,
        "total_rows": sum(counts.values()),
    }


@router.get("/tables")
def list_tables() -> Dict[str, List[str]]:
    insp = inspect(engine)
    names = [str(n) for n in insp.get_table_names() if n]
    return {"tables": names}


@router.get("/schema")
def schema() -> Dict[str, Any]:
    insp = inspect(engine)
    data: Dict[str, Any] = {}
    for table in [t for t in insp.get_table_names() if t]:
        cols = []
        for col in insp.get_columns(table):
            cols.append({
                "name": col.get("name"),
                "type": str(col.get("type")),
                "nullable": bool(col.get("nullable")),
                "default": str(col.get("default")) if col.get("default") is not None else None,
                "primary_key": bool(col.get("primary_key")),
            })
        try:
            with engine.connect() as conn:
                rc = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        except Exception:
            rc = None
        data[table] = {"columns": cols, "row_count": rc}
    return {"schema": data}


@router.get("/data")
def table_data(
    table: str = Query(...),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    insp = inspect(engine)
    tables = set([t for t in insp.get_table_names() if t])
    if table not in tables:
        raise HTTPException(status_code=400, detail=f"Unknown table: {table}")
    offset = (page - 1) * page_size
    total = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0
    rows = db.execute(text(f"SELECT * FROM {table} LIMIT :limit OFFSET :offset"), {"limit": page_size, "offset": offset}).mappings().all()
    return {
        "table": table,
        "total": int(total),
        "page": page,
        "page_size": page_size,
        "rows": [dict(r) for r in rows],
    }


@router.get("/export")
def export_table(
    table: str = Query(...),
    format: str = Query("json", pattern="^(json|csv)$"),
    db: Session = Depends(get_db),
):
    insp = inspect(engine)
    tables = set([t for t in insp.get_table_names() if t])
    if table not in tables:
        raise HTTPException(status_code=400, detail=f"Unknown table: {table}")
    rows = db.execute(text(f"SELECT * FROM {table}" )).mappings().all()
    data = [dict(r) for r in rows]
    if format == "json":
        return Response(content=json.dumps(data, default=str), media_type="application/json")
    output = io.StringIO()
    if data:
        writer = csv.DictWriter(output, fieldnames=list(data[0].keys()))
        writer.writeheader()
        writer.writerows(data)
    return Response(content=output.getvalue(), media_type="text/csv")
