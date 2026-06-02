from fastapi import APIRouter, Request
from utils.auth import get_current_user
from utils.rate_limit import rate_limit
from core.db import get_sql_connection

router = APIRouter()

def buscar(tabla, campo, valor, limite=50):
    conn = get_sql_connection()
    cur = conn.cursor()

    # Consulta completa solo para contar
    cur.execute(f"SELECT COUNT(*) FROM {tabla} WHERE [{campo}] = ?", valor)
    total = cur.fetchone()[0]

    # Consulta limitada solo para mostrar
    cur.execute(f"""
        SELECT TOP {limite} *
        FROM {tabla}
        WHERE [{campo}] = ?
    """, valor)

    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    conn.close()

    data = [{c: str(v) if v else "" for c, v in zip(cols, r)} for r in rows]

    return {
        "data": data,
        "total": total
    }

@router.get("/buscar")
@rate_limit(6)
def buscar_tabla1(request: Request, campo: str, valor: str):
    get_current_user(request)
    return buscar(
        "[NEPS_Automatico].[dbo].[BASE_GENERAL_INICIAL]",
        campo,
        valor
    )

@router.get("/buscar_tabla2")
@rate_limit(6)
def buscar_tabla2(request: Request, campo: str, valor: str):
    get_current_user(request)
    return buscar(
        "[NEPS_Automatico].[dbo].[TBL_BASE_SIN_ASIGNAR_PROCESABLES]",
        campo,
        valor
    )
