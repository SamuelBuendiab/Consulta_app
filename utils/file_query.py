# file_query.py
import csv
import io
from typing import List
import pyodbc

def leer_radicados_desde_txt(file_content: bytes) -> List[str]:
    """
    Recibe contenido de archivo y devuelve lista de radicados como strings.
    Normaliza ceros a la izquierda a 9 dígitos (ajustar según tu DB).
    """
    text = file_content.decode("utf-8")
    radicados = [line.strip() for line in text.splitlines() if line.strip()]
    radicados = [str(r).zfill(9) for r in radicados]
    return radicados


def consultar_radicados(radicados: List[str], tabla: str, conn) -> List[dict]:
    """
    Consulta los radicados en la tabla especificada usando tabla temporal para acelerar
    la búsqueda con miles de registros.
    """
    if not radicados:
        return []

    resultados = []
    batch_size = 1000  # insertar en lotes para no colapsar SQL

    try:
        cur = conn.cursor()

        # 1️⃣ Crear tabla temporal
        cur.execute("IF OBJECT_ID('tempdb..#TempRadicados') IS NOT NULL DROP TABLE #TempRadicados;")
        cur.execute("CREATE TABLE #TempRadicados (RADICADO VARCHAR(20));")
        conn.commit()

# 2️⃣ Insertar los radicados en batches
        total = len(radicados)
        for i in range(0, total, batch_size):
            batch = radicados[i:i+batch_size]
        # ✅ Preparar lista de tuplas [(r1,), (r2,), ...]
            batch_tuples = [(r,) for r in batch]
        # ✅ Ejecutar insert de todos los radicados del batch
            cur.executemany("INSERT INTO #TempRadicados (RADICADO) VALUES (?)", batch_tuples)
            conn.commit()
            print(f"[INFO] Insertados {min(i+batch_size, total)}/{total} radicados en tabla temporal")

# 3️⃣ Hacer JOIN con la tabla principal
        query_join = f"SELECT b.* FROM {tabla} b JOIN #TempRadicados t ON b.RADICADO = t.RADICADO"
        cur.execute(query_join)
        columns = [c[0] for c in cur.description]
        rows = cur.fetchall()

        if not rows:
            return [{"error": "No se encontraron registros para los radicados proporcionados"}]


        # 4️⃣ Mapear resultados
        for row in rows:
            resultados.append({
                col: str(val) if val is not None else "" 
                for col, val in zip(columns, row)
            })

        # 5️⃣ Borrar tabla temporal
        cur.execute("DROP TABLE #TempRadicados;")
        conn.commit()

    except Exception as e:
        resultados.append({"error": str(e)})

    return resultados


def generar_csv(data: List[dict]) -> bytes:
    """
    Genera CSV en memoria y devuelve bytes.
    """
    if not data:
        return b""

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue().encode("utf-8")
