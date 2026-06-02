from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.responses import StreamingResponse, JSONResponse
from utils.auth import get_current_user
from utils.rate_limit import rate_limit
from core.db import get_sql_connection
from utils.file_query import leer_radicados_desde_txt, consultar_radicados, generar_csv
import io
from datetime import datetime

router = APIRouter()



@router.post("/subir_radicados")
@rate_limit(10)
def subir_txt(
    request: Request,
    tabla: str = Form(...),
    file: UploadFile = File(...)
):
    get_current_user(request)

    tablas_permitidas = {
        "base_general": {
            "sql": "[NEPS_Automatico].[dbo].[BASE_GENERAL_INICIAL]",
            "label": "BASE_GENERAL_INICIAL"
        },
        "sin_asignar": {
            "sql": "[NEPS_Automatico].[dbo].[TBL_BASE_SIN_ASIGNAR_PROCESABLES]",
            "label": "BASE_SIN_ASIGNAR_PROCESABLES"
        }
    }


    if tabla not in tablas_permitidas:
        return {"error": "Tabla no permitida"}
    
    if not file.filename.lower().endswith(".txt"):
        return JSONResponse(
            {"error": "Solo se permiten archivos .txt"},
            status_code=400
    )
    

    nombre_tabla_sql = tablas_permitidas[tabla]["sql"]
    radicados = leer_radicados_desde_txt(file.file.read())
    conn = get_sql_connection()
    resultados = consultar_radicados(radicados, nombre_tabla_sql, conn)
    conn.close()

    csv = generar_csv(resultados)

    nombre_tabla = tablas_permitidas[tabla]["label"]
    fecha = datetime.now().strftime("%Y-%m-%d")
    filename = f"{nombre_tabla}_{fecha}_.csv"

    return StreamingResponse(
        io.BytesIO(csv),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
