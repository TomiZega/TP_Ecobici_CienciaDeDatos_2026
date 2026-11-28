"""
gold.py - Capa Gold del pipeline Ecobici (Tarea 4)

Lee data/silver/ y construye un modelo estrella en data/gold/:
    dim_fecha/data.parquet
    dim_estacion/data.parquet
    dim_usuario/data.parquet
    fact_viajes/data.parquet

Se usan los ids naturales como claves (sin claves sustitutas), como pide el enunciado.
Aquí no hay lógica de limpieza: eso es de silver.

Se puede ejecutar solo (python src/gold.py) o desde main.py (generar_gold()).
Es idempotente: cada tabla se escribe siempre en el mismo archivo y lo reemplaza.
"""
import pandas as pd
from pathlib import Path

RUTA_SILVER = Path("data/silver")
RUTA_GOLD = Path("data/gold")


# =====================================================================
# Esquemas de las tablas gold (según las tablas del enunciado)
# =====================================================================

ESQUEMA_DIM_FECHA = {
    "fecha_key": "Int64",
    "fecha": "datetime64[ns]",
    "anio": "Int64",
    "mes": "Int64",
    "dia": "Int64",
    "dia_semana": "string",
    "es_fin_de_semana": "bool",
}

ESQUEMA_DIM_ESTACION = {
    "id_estacion": "Int64",
    "nombre_estacion": "string",
    "primer_anio": "Int64",
    "ultimo_anio": "Int64",
}

ESQUEMA_DIM_USUARIO = {
    "id_usuario": "string",
    "genero": "string",
    "edad": "Int64",
    "rango_etario": "string",
    "anio_alta": "Int64",
}

ESQUEMA_FACT_VIAJES = {
    "id_viaje": "string",
    "fecha_key": "Int64",
    "hora_inicio": "Int64",
    "id_estacion_origen": "Int64",
    "id_estacion_destino": "Int64",
    "id_usuario": "string",
    "duracion_min": "float64",
    "es_circular": "bool",
}

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

# Edad -> rango etario. Los límites son inclusivos: 16-25, 26-35, 36-50 y 51+.
# La edad nula (silver deja en nulo las edades fuera de 16-90) queda como DESCONOCIDO.
LIMITES_RANGO_ETARIO = [15, 25, 35, 50, float("inf")]
ETIQUETAS_RANGO_ETARIO = ["16-25", "26-35", "36-50", "51+"]


# =====================================================================
# dim_fecha: "Una fila por cada día del período cubierto por los datos."
# Va desde el primer hasta el último día con viajes (fecha de inicio),
# incluidos los días intermedios sin viajes.
# =====================================================================

def construir_dim_fecha(viajes: pd.DataFrame) -> pd.DataFrame:
    dias = viajes["fecha_hora_inicio"].dt.normalize()
    fechas = pd.date_range(dias.min(), dias.max(), freq="D")

    df = pd.DataFrame({"fecha": pd.Series(fechas).astype("datetime64[ns]")})
    df["fecha_key"] = (df["fecha"].dt.year * 10000 + df["fecha"].dt.month * 100
                       + df["fecha"].dt.day).astype("Int64")
    df["anio"] = df["fecha"].dt.year.astype("Int64")
    df["mes"] = df["fecha"].dt.month.astype("Int64")
    df["dia"] = df["fecha"].dt.day.astype("Int64")
    df["dia_semana"] = df["fecha"].dt.day_of_week.map(lambda i: DIAS_SEMANA[i]).astype("string")
    df["es_fin_de_semana"] = df["fecha"].dt.day_of_week >= 5   # sábado (5) o domingo (6)
    return df[list(ESQUEMA_DIM_FECHA)]


# =====================================================================
# dim_estacion: "Una fila por estación, construida a partir de las
# estaciones de origen y de destino de silver. Si una misma estación
# aparece con distintos nombres en distintos años, quedate con el nombre
# del año más reciente."
# Si en ese año más reciente hay más de un nombre para el mismo id, gana el
# más frecuente (y, en empate, el primero por orden alfabético).
# =====================================================================

def _conteo_estaciones(viajes: pd.DataFrame, lado: str) -> pd.DataFrame:
    df = viajes[[f"id_estacion_{lado}", f"nombre_estacion_{lado}", "anio_fuente"]].rename(
        columns={f"id_estacion_{lado}": "id_estacion", f"nombre_estacion_{lado}": "nombre_estacion"})
    return (df.groupby(["id_estacion", "nombre_estacion", "anio_fuente"], dropna=False)
              .size().rename("n").reset_index())


def construir_dim_estacion(viajes: pd.DataFrame) -> pd.DataFrame:
    conteo = pd.concat([_conteo_estaciones(viajes, "origen"), _conteo_estaciones(viajes, "destino")],
                       ignore_index=True)
    conteo = (conteo.groupby(["id_estacion", "nombre_estacion", "anio_fuente"], dropna=False)["n"]
                    .sum().reset_index())

    anios = (conteo.groupby("id_estacion")["anio_fuente"]
                   .agg(primer_anio="min", ultimo_anio="max").reset_index())

    # nombre del año más reciente (se ignoran los nombres nulos: solo valen si no hay otro)
    nombres = (conteo[conteo["nombre_estacion"].notna()]
               .sort_values(["id_estacion", "anio_fuente", "n", "nombre_estacion"],
                            ascending=[True, False, False, True])
               .drop_duplicates("id_estacion")[["id_estacion", "nombre_estacion"]])

    dim = anios.merge(nombres, on="id_estacion", how="left")
    dim = dim.astype({"id_estacion": "Int64", "nombre_estacion": "string",
                      "primer_anio": "Int64", "ultimo_anio": "Int64"})
    return dim[list(ESQUEMA_DIM_ESTACION)].sort_values("id_estacion").reset_index(drop=True)


# =====================================================================
# dim_usuario: "Una fila por usuario, a partir de silver/usuarios."
# =====================================================================

def construir_dim_usuario(usuarios: pd.DataFrame) -> pd.DataFrame:
    df = usuarios[["id_usuario", "genero", "edad", "fecha_alta"]].copy()
    rango = pd.cut(df["edad"].astype("float64"), bins=LIMITES_RANGO_ETARIO,
                   labels=ETIQUETAS_RANGO_ETARIO)
    df["rango_etario"] = rango.astype("string").fillna("DESCONOCIDO")
    df["anio_alta"] = df["fecha_alta"].dt.year.astype("Int64")
    return df[list(ESQUEMA_DIM_USUARIO)].reset_index(drop=True)


# =====================================================================
# fact_viajes: "Una fila por viaje válido de silver."
# =====================================================================

def construir_fact_viajes(viajes: pd.DataFrame) -> pd.DataFrame:
    inicio = viajes["fecha_hora_inicio"]
    fact = pd.DataFrame({
        "id_viaje": viajes["id_viaje"],
        "fecha_key": (inicio.dt.year.astype("Int64") * 10000
                      + inicio.dt.month.astype("Int64") * 100
                      + inicio.dt.day.astype("Int64")),
        "hora_inicio": inicio.dt.hour.astype("Int64"),
        "id_estacion_origen": viajes["id_estacion_origen"],
        "id_estacion_destino": viajes["id_estacion_destino"],
        "id_usuario": viajes["id_usuario"],   # puede ser nulo (2016 no lo trae)
        "duracion_min": (viajes["duracion_seg"] / 60).astype("float64").round(1),
        "es_circular": (viajes["id_estacion_origen"] == viajes["id_estacion_destino"])
                       .fillna(False).astype(bool),
    })
    return fact[list(ESQUEMA_FACT_VIAJES)].reset_index(drop=True)


# =====================================================================
# Verificaciones ("Cómo verificar que está bien")
# =====================================================================

def validar_esquema(df: pd.DataFrame, esquema: dict) -> None:
    """Lanza un error si las columnas o los tipos no coinciden con el esquema."""
    if list(df.columns) != list(esquema.keys()):
        raise ValueError(f"Columnas distintas.\nObtenidas: {list(df.columns)}\nEsperadas: {list(esquema.keys())}")
    for col, tipo in esquema.items():
        if str(df[col].dtype) != tipo:
            raise ValueError(f"Tipo incorrecto en '{col}': {df[col].dtype} (esperado {tipo})")


def verificar_gold(n_silver: int, fact: pd.DataFrame, dim_fecha: pd.DataFrame,
                   dim_estacion: pd.DataFrame, dim_usuario: pd.DataFrame) -> dict:
    # - fact_viajes tiene tantas filas como silver/viajes
    print(f"  filas: silver/viajes {n_silver} | fact_viajes {len(fact)}")
    if len(fact) != n_silver:
        raise ValueError("fact_viajes no tiene las mismas filas que silver/viajes")

    # - las claves de cada dimensión son únicas, y id_viaje también
    for nombre, serie in [("dim_fecha.fecha_key", dim_fecha["fecha_key"]),
                          ("dim_estacion.id_estacion", dim_estacion["id_estacion"]),
                          ("dim_usuario.id_usuario", dim_usuario["id_usuario"]),
                          ("fact_viajes.id_viaje", fact["id_viaje"])]:
        if not serie.is_unique:
            raise ValueError(f"{nombre} no es único")

    # - todo fecha_key existe en dim_fecha y todo id de estación existe en dim_estacion
    if not fact["fecha_key"].isin(dim_fecha["fecha_key"]).all():
        raise ValueError("hay fecha_key en fact_viajes que no existe en dim_fecha")
    ids_estacion = dim_estacion["id_estacion"]
    for col in ["id_estacion_origen", "id_estacion_destino"]:
        if not fact[col].isin(ids_estacion).all():
            raise ValueError(f"hay {col} en fact_viajes que no existe en dim_estacion")
    print("  claves únicas y claves foráneas OK")

    # - viajes con id_usuario que no aparece en dim_usuario (no es un error: se informa)
    con_usuario = fact[fact["id_usuario"].notna()]
    sin_match = ~con_usuario["id_usuario"].isin(dim_usuario["id_usuario"])
    resumen = {
        "viajes_sin_id_usuario": int(fact["id_usuario"].isna().sum()),
        "viajes_con_id_usuario": len(con_usuario),
        "viajes_usuario_no_esta_en_dim": int(sin_match.sum()),
    }
    print(f"  viajes sin id_usuario (nulo): {resumen['viajes_sin_id_usuario']}")
    print(f"  viajes con id_usuario: {resumen['viajes_con_id_usuario']} | "
          f"cuyo usuario NO está en dim_usuario: {resumen['viajes_usuario_no_esta_en_dim']}")
    por_anio = sin_match.groupby(con_usuario["fecha_key"] // 10000).agg(["sum", "size"])
    print("  por año (no están en dim_usuario / viajes con id):")
    print(por_anio.rename(columns={"sum": "no_estan", "size": "con_id"}).to_string())
    return resumen


# =====================================================================
# Orquestación
# =====================================================================

def guardar_parquet(df: pd.DataFrame, carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / "data.parquet", index=False)  # siempre el mismo archivo: idempotente


def generar_gold() -> None:
    columnas = ["id_viaje", "fecha_hora_inicio", "duracion_seg", "id_estacion_origen",
                "nombre_estacion_origen", "id_estacion_destino", "nombre_estacion_destino",
                "id_usuario", "anio_fuente"]
    viajes = pd.read_parquet(RUTA_SILVER / "viajes" / "data.parquet", columns=columnas)
    usuarios = pd.read_parquet(RUTA_SILVER / "usuarios" / "data.parquet")
    print(f"silver/viajes: {len(viajes)} filas | silver/usuarios: {len(usuarios)} filas")

    dim_fecha = construir_dim_fecha(viajes)
    dim_estacion = construir_dim_estacion(viajes)
    dim_usuario = construir_dim_usuario(usuarios)
    fact = construir_fact_viajes(viajes)
    n_silver = len(viajes)
    del viajes, usuarios

    print("\nVerificaciones:")
    verificar_gold(n_silver, fact, dim_fecha, dim_estacion, dim_usuario)

    for nombre, tabla, esquema in [("dim_fecha", dim_fecha, ESQUEMA_DIM_FECHA),
                                   ("dim_estacion", dim_estacion, ESQUEMA_DIM_ESTACION),
                                   ("dim_usuario", dim_usuario, ESQUEMA_DIM_USUARIO),
                                   ("fact_viajes", fact, ESQUEMA_FACT_VIAJES)]:
        validar_esquema(tabla, esquema)   # siempre antes de guardar
        guardar_parquet(tabla, RUTA_GOLD / nombre)
        print(f"{nombre}: {len(tabla)} filas")

    print("\nGold generado en", RUTA_GOLD)


if __name__ == "__main__":
    generar_gold()