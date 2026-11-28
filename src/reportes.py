"""
reportes.py - Reportes del pipeline Ecobici (Tarea 5)

Genera cinco CSV en data/gold/reportes/. Los reportes 1 a 4 se arman SOLO desde
las tablas gold; el reporte 5 usa además los conteos de bronze, silver y cuarentena
(excepción que hace el enunciado).

Se puede ejecutar solo (python src/reportes.py) o desde main.py (generar_reportes()).
"""
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path

RUTA_BRONZE = Path("data/bronze")
RUTA_SILVER = Path("data/silver")
RUTA_GOLD = Path("data/gold")
RUTA_REPORTES = RUTA_GOLD / "reportes"
ANIOS = [2016, 2019, 2024]

ORDEN_RANGO_ETARIO = ["16-25", "26-35", "36-50", "51+", "DESCONOCIDO"]


def leer_gold():
    fact = pd.read_parquet(RUTA_GOLD / "fact_viajes" / "data.parquet",
                           columns=["fecha_key", "id_estacion_origen", "id_usuario",
                                    "duracion_min", "es_circular"])
    dim_fecha = pd.read_parquet(RUTA_GOLD / "dim_fecha" / "data.parquet")
    dim_estacion = pd.read_parquet(RUTA_GOLD / "dim_estacion" / "data.parquet")
    dim_usuario = pd.read_parquet(RUTA_GOLD / "dim_usuario" / "data.parquet")
    return fact, dim_fecha, dim_estacion, dim_usuario


def agregar_anio_mes(fact: pd.DataFrame, dim_fecha: pd.DataFrame) -> pd.DataFrame:
    """Suma anio y mes a los hechos, tomados de dim_fecha (año de la fecha de inicio)."""
    return fact.merge(dim_fecha[["fecha_key", "anio", "mes"]], on="fecha_key", how="left")


# ---------------------------------------------------------------------
# Reporte 1: viajes_por_mes.csv - Cantidad de viajes por año y mes.
# ---------------------------------------------------------------------

def reporte_viajes_por_mes(fact: pd.DataFrame) -> pd.DataFrame:
    return (fact.groupby(["anio", "mes"]).size()
                .rename("cantidad_viajes").reset_index())


# ---------------------------------------------------------------------
# Reporte 2: top10_estaciones_por_anio.csv - Las 10 estaciones con más viajes
# iniciados en cada año. Empates: gana el id de estación menor.
# ---------------------------------------------------------------------

def reporte_top10_estaciones(fact: pd.DataFrame, dim_estacion: pd.DataFrame) -> pd.DataFrame:
    por_estacion = (fact.groupby(["anio", "id_estacion_origen"]).size()
                        .rename("cantidad_viajes").reset_index())
    por_estacion = por_estacion.merge(
        dim_estacion[["id_estacion", "nombre_estacion"]],
        left_on="id_estacion_origen", right_on="id_estacion", how="left")
    por_estacion = por_estacion.sort_values(["anio", "cantidad_viajes", "id_estacion"],
                                            ascending=[True, False, True])
    top = por_estacion.groupby("anio").head(10).copy()
    top["ranking"] = top.groupby("anio").cumcount() + 1
    return top[["anio", "ranking", "nombre_estacion", "cantidad_viajes"]].reset_index(drop=True)


def comparar_top10(top: pd.DataFrame) -> None:
    """Responde '¿Cambian de un año a otro?': cuántas estaciones del top 10 se repiten."""
    conjuntos = {int(a): set(g["nombre_estacion"].dropna()) for a, g in top.groupby("anio")}
    anios = sorted(conjuntos)
    for a, b in zip(anios, anios[1:]):
        comunes = conjuntos[a] & conjuntos[b]
        print(f"  top 10 de {a} y de {b}: {len(comunes)} estaciones en común "
              f"({', '.join(sorted(comunes)) or 'ninguna'})")


# ---------------------------------------------------------------------
# Reporte 3: duracion_por_rango_y_genero.csv - Duración promedio según rango
# etario y género del usuario. Solo cuentan los viajes cuyo usuario está en
# dim_usuario (inner join): los demás no tienen rango ni género.
# ---------------------------------------------------------------------

def reporte_duracion_rango_genero(fact: pd.DataFrame, dim_usuario: pd.DataFrame) -> pd.DataFrame:
    con_usuario = fact[["id_usuario", "duracion_min"]].merge(
        dim_usuario[["id_usuario", "rango_etario", "genero"]], on="id_usuario", how="inner")
    res = (con_usuario.groupby(["rango_etario", "genero"])
                      .agg(cantidad_viajes=("duracion_min", "size"),
                           duracion_promedio_min=("duracion_min", "mean"))
                      .reset_index())
    res["duracion_promedio_min"] = res["duracion_promedio_min"].round(1)
    res["_orden"] = res["rango_etario"].map({r: i for i, r in enumerate(ORDEN_RANGO_ETARIO)})
    return (res.sort_values(["_orden", "genero"]).drop(columns="_orden").reset_index(drop=True))


# ---------------------------------------------------------------------
# Reporte 4: viajes_circulares.csv - Porcentaje de viajes que terminan en la
# misma estación donde empezaron, por año.
# ---------------------------------------------------------------------

def reporte_viajes_circulares(fact: pd.DataFrame) -> pd.DataFrame:
    res = (fact.groupby("anio")
               .agg(total_viajes=("es_circular", "size"), viajes_circulares=("es_circular", "sum"))
               .reset_index())
    res["porcentaje_circulares"] = (res["viajes_circulares"] / res["total_viajes"] * 100).round(2)
    return res


# ---------------------------------------------------------------------
# Reporte 5: calidad_por_anio.csv - Resumen de calidad por año de origen, con
# los conteos de bronze, silver y cuarentena (excepción a la regla de solo gold).
# ---------------------------------------------------------------------

def reporte_calidad_por_anio() -> pd.DataFrame:
    silver = pd.read_parquet(RUTA_SILVER / "viajes" / "data.parquet", columns=["anio_fuente"])
    cuarentena = pd.read_parquet(RUTA_SILVER / "viajes_cuarentena" / "data.parquet", columns=["anio_fuente"])
    n_silver = silver["anio_fuente"].value_counts()
    n_cuarentena = cuarentena["anio_fuente"].value_counts()

    filas = []
    for anio in ANIOS:
        bronze = pq.ParquetFile(RUTA_BRONZE / "recorridos" / f"anio={anio}" / "data.parquet").metadata.num_rows
        s, c = int(n_silver.get(anio, 0)), int(n_cuarentena.get(anio, 0))
        if bronze != s + c:
            raise ValueError(f"{anio}: bronze {bronze} no es silver {s} + cuarentena {c}")
        filas.append({"anio": anio, "filas_bronze": bronze, "filas_silver": s,
                      "filas_cuarentena": c, "porcentaje_cuarentena": round(c / bronze * 100, 2)})
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------

def guardar_csv(df: pd.DataFrame, nombre: str) -> None:
    RUTA_REPORTES.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_REPORTES / nombre, index=False)   # siempre el mismo archivo: idempotente
    print(f"\n{nombre} ({len(df)} filas)")
    print(df.head(12).to_string(index=False))


def generar_reportes() -> None:
    fact, dim_fecha, dim_estacion, dim_usuario = leer_gold()
    fact = agregar_anio_mes(fact, dim_fecha)

    guardar_csv(reporte_viajes_por_mes(fact), "viajes_por_mes.csv")

    top = reporte_top10_estaciones(fact, dim_estacion)
    guardar_csv(top, "top10_estaciones_por_anio.csv")
    comparar_top10(top)

    excluidos = int((~fact["id_usuario"].isin(dim_usuario["id_usuario"])).sum())
    guardar_csv(reporte_duracion_rango_genero(fact, dim_usuario), "duracion_por_rango_y_genero.csv")
    print(f"  (excluidos por no tener usuario en dim_usuario: {excluidos} de {len(fact)} viajes)")

    guardar_csv(reporte_viajes_circulares(fact), "viajes_circulares.csv")
    guardar_csv(reporte_calidad_por_anio(), "calidad_por_anio.csv")
    print("\nReportes generados en", RUTA_REPORTES)


if __name__ == "__main__":
    generar_reportes()