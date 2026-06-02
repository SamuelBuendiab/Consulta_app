from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse, JSONResponse
from utils.auth import get_current_user
from core.db import get_sql_connection
from utils.file_query import generar_csv
from datetime import datetime
from utils.rate_limit import rate_limit

router = APIRouter()

@router.get("/exportar")
@rate_limit(5)
def exportar(request: Request, tabla: int, campo: str, valor: str):
    get_current_user(request)

    tablas = {
        1: {
            "sql": "[NEPS_Automatico].[dbo].[BASE_GENERAL_INICIAL]",
            "label": "BASE_GENERAL_INICIAL"
        },
        2: {
            "sql": "[NEPS_Automatico].[dbo].[TBL_BASE_SIN_ASIGNAR_PROCESABLES]",
            "label": "BASE_SIN_ASIGNAR_PROCESABLES"
        }
    }


    conn = get_sql_connection()
    cur = conn.cursor()
    cur.execute(
    f"SELECT * FROM {tablas[tabla]['sql']} WHERE [{campo}] = ?",
    valor
    )


    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    conn.close()

    if not rows:
        return JSONResponse({"error": "Sin datos"}, 404)

    data = [{c: str(v) if v else "" for c, v in zip(cols, r)} for r in rows]
    csv = generar_csv(data)

    fecha = datetime.now().strftime("%Y-%m-%d")
    nombre_tabla = tablas[tabla]["label"]
    filename = f"{nombre_tabla}_{campo}_{valor}_{fecha}.csv"


    return StreamingResponse(
        iter([csv]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
