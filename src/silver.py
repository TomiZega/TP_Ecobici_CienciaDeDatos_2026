"""
silver.py - Capa Silver del pipeline Ecobici (Tarea 3)

Lee data/bronze/ y deja en data/silver/:
    viajes/data.parquet              viajes válidos (esquema canónico)
    viajes_cuarentena/data.parquet   viajes rechazados, con la columna 'motivo'
    usuarios/data.parquet            usuarios limpios

Se puede ejecutar solo (python src/silver.py) o desde main.py (generar_silver()).
Es idempotente: cada tabla se escribe siempre en el mismo archivo y lo reemplaza.
"""
import pandas as pd
from pathlib import Path

RUTA_BRONZE = Path("data/bronze")
RUTA_SILVER = Path("data/silver")
ANIOS = [2016, 2019, 2024]


# =====================================================================
# Paso 1: Conocer el esquema canónico
# "El esquema canónico es el formato al que tienen que llegar todos los
#  años. Ya está definido; tu trabajo es transformar los datos para que
#  cumplan con él."
# =====================================================================

ESQUEMA_VIAJES = {
    "id_viaje": "string",
    "fecha_hora_inicio": "datetime64[ns]",
    "fecha_hora_fin": "datetime64[ns]",
    "duracion_seg": "Int64",
    "id_estacion_origen": "Int64",
    "nombre_estacion_origen": "string",
    "id_estacion_destino": "Int64",
    "nombre_estacion_destino": "string",
    "id_usuario": "string",
    "anio_fuente": "Int64",
}

ESQUEMA_USUARIOS = {
    "id_usuario": "string",
    "genero": "string",
    "edad": "Int64",
    "fecha_alta": "datetime64[ns]",
    "anio_fuente": "Int64",
}

ESQUEMA_CUARENTENA = {**ESQUEMA_VIAJES, "motivo": "string"}

COLUMNAS_CANONICAS_VIAJES = list(ESQUEMA_VIAJES)
COLUMNAS_CANONICAS_USUARIOS = list(ESQUEMA_USUARIOS)


# =====================================================================
# Paso 2: Escribir el mapeo de columnas
# "Con la tabla de la Tarea 1, armá un diccionario que diga, para cada
#  año, qué columna original corresponde a cada columna canónica."
# Si un año no trae una columna, no va en el mapeo: renombrar() la crea
# vacía con reindex.
# =====================================================================

MAPEO_VIAJES = {
    2016: {
        # 2016 no trae id_viaje ni id_usuario
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "duracion_recorrido": "duracion_seg",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
        "_anio": "anio_fuente",
    },
    2019: {
        "Id_recorrido": "id_viaje",
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "duracion_recorrido": "duracion_seg",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
        "id_usuario": "id_usuario",
        "_anio": "anio_fuente",
    },
    2024: {
        "id_recorrido": "id_viaje",
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "duracion_recorrido": "duracion_seg",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
        "id_usuario": "id_usuario",
        "_anio": "anio_fuente",
    },
}

MAPEO_USUARIOS = {
    2016: {
        "id_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "_anio": "anio_fuente",
    },
    2019: {
        "ID_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "_anio": "anio_fuente",
    },
    2024: {
        "id_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "_anio": "anio_fuente",
    },
}


def renombrar(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df = df.rename(columns=MAPEO_VIAJES[anio])
    return df.reindex(columns=COLUMNAS_CANONICAS_VIAJES)  # las que faltan quedan como NaN


def renombrar_usuarios(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df = df.rename(columns=MAPEO_USUARIOS[anio])
    return df.reindex(columns=COLUMNAS_CANONICAS_USUARIOS)


# =====================================================================
# Paso 3: Convertir tipos y calcular columnas faltantes
# =====================================================================

# ---------------------------------------------------------------------
# "Convertí las fechas con pd.to_datetime(..., format=..., errors="coerce").
#  Usá el formato que corresponda a cada año. Con errors="coerce", las
#  fechas que no se puedan interpretar quedan como NaT en lugar de cortar
#  el programa; esas filas se van a ir a cuarentena en el paso 5."
# ---------------------------------------------------------------------

FORMATO_FECHA_VIAJES = {
    2016: "%Y-%m-%d %H:%M:%S",
    2019: "%Y-%m-%d %H:%M:%S",
    2024: "%Y-%m-%d %H:%M:%S",
}

FORMATO_FECHA_USUARIOS = {
    2016: "%d-%m-%y",    # sin hora
    2019: "%Y-%m-%d",
    2024: "%Y-%m-%d",
}


def convertir_fechas_viajes(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    for col in ["fecha_hora_inicio", "fecha_hora_fin"]:
        # astype ns: según la versión de pandas, to_datetime devuelve us
        df[col] = pd.to_datetime(
            df[col], format=FORMATO_FECHA_VIAJES[anio], errors="coerce"
        ).astype("datetime64[ns]")
    return df


def convertir_fechas_usuarios(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df["fecha_alta"] = pd.to_datetime(
        df["fecha_alta"], format=FORMATO_FECHA_USUARIOS[anio], errors="coerce"
    ).astype("datetime64[ns]")
    return df


# ---------------------------------------------------------------------
# "Convertí los ids de estación a número con pd.to_numeric(...,
#  errors="coerce").astype("Int64")."
# 2019 trae el sufijo 'BAEcobici' pegado al número (ej. '5BAEcobici').
# ---------------------------------------------------------------------

def limpiar_id_estacion(serie: pd.Series) -> pd.Series:
    """Quita el sufijo 'BAEcobici' (2019) y espacios. No afecta a 2016 ni 2024."""
    return serie.str.replace("BAEcobici", "", regex=False).str.strip()


def convertir_ids_estacion(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["id_estacion_origen", "id_estacion_destino"]:
        limpio = limpiar_id_estacion(df[col])
        df[col] = pd.to_numeric(limpio, errors="coerce").astype("Int64")
    return df


# ---------------------------------------------------------------------
# id_usuario: el origen puede traerlo con el sufijo 'BAEcobici' (viajes 2019,
# ej. '6243BAEcobici') o como decimal ('1039158.0', viajes 2024). Se normaliza
# para que coincida con el id de la tabla de usuarios.
# ---------------------------------------------------------------------

def limpiar_id_usuario(serie: pd.Series) -> pd.Series:
    return (serie.astype("string").str.strip()
                 .str.replace("BAEcobici", "", regex=False)
                 .str.removesuffix(".0"))


# ---------------------------------------------------------------------
# "Si el año no trae la duración, o la trae en otra unidad, calculala como
#  (fecha_hora_fin - fecha_hora_inicio).dt.total_seconds()."
# 2016 la trae como 'HH:MM:SS' (otra unidad): se calcula.
# 2019 y 2024 la traen en segundos (2019 con coma de miles, ej. '2,814'):
# se convierte la original.
# ---------------------------------------------------------------------

ANIOS_DURACION_CALCULADA = {2016}

CONVERSOR_DURACION = {
    2019: lambda s: pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce"),
    2024: lambda s: pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce"),
}


def convertir_duracion(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    if anio in ANIOS_DURACION_CALCULADA:
        segundos = (df["fecha_hora_fin"] - df["fecha_hora_inicio"]).dt.total_seconds()
    else:
        segundos = CONVERSOR_DURACION[anio](df["duracion_seg"])
    df["duracion_seg"] = segundos.round().astype("Int64")
    return df


# ---------------------------------------------------------------------
# id_viaje: 2016 no lo trae. Se genera por posición dentro del año
# completo (ej. '2016-00000001'), para que la columna sea única y no
# choque con los ids de 2019 y 2024. No sirve para detectar duplicados.
# ---------------------------------------------------------------------

def generar_id_viaje(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    if df["id_viaje"].isna().all():
        posicion = pd.Series(range(1, len(df) + 1), index=df.index).astype(str).str.zfill(8)
        df["id_viaje"] = f"{anio}-" + posicion
    return df


# ---------------------------------------------------------------------
# "Agregá la columna anio_fuente."
# (además se fijan como string las columnas de texto del esquema)
# ---------------------------------------------------------------------

def agregar_anio_fuente(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df["anio_fuente"] = pd.Series(anio, index=df.index).astype("Int64")
    return df


def convertir_texto(df: pd.DataFrame, columnas: list) -> pd.DataFrame:
    for col in columnas:
        df[col] = df[col].astype("string")
    return df


# ---------------------------------------------------------------------
# Paso 3 completo: junta las consignas anteriores
# ---------------------------------------------------------------------

def convertir_tipos(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df = df.copy()
    df = convertir_fechas_viajes(df, anio)
    df = convertir_ids_estacion(df)
    df = convertir_duracion(df, anio)
    df = generar_id_viaje(df, anio)
    df = agregar_anio_fuente(df, anio)
    df["id_usuario"] = limpiar_id_usuario(df["id_usuario"])
    df = convertir_texto(df, ["id_viaje", "nombre_estacion_origen",
                              "nombre_estacion_destino", "id_usuario"])
    return df


def convertir_tipos_usuarios(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    df = df.copy()
    df = convertir_fechas_usuarios(df, anio)
    df["edad"] = pd.to_numeric(df["edad"], errors="coerce").astype("Int64")
    df = agregar_anio_fuente(df, anio)
    df["id_usuario"] = limpiar_id_usuario(df["id_usuario"])
    df = convertir_texto(df, ["id_usuario", "genero"])
    return df


# =====================================================================
# Paso 4: Normalizar valores
# =====================================================================

# ---------------------------------------------------------------------
# "Nombres de estación: quitá espacios al principio y al final, pasá todo
#  a mayúsculas y reemplazá espacios múltiples por uno solo."
# Decisiones extra (van a DECISIONES.md): se quita el prefijo 'NNN - '
# (2019 y 2024) y los acentos (incluida la Ñ), para que la misma estación
# quede escrita igual en los tres años.
# ---------------------------------------------------------------------

def quitar_acentos(serie: pd.Series) -> pd.Series:
    # Ojo: string normal (no raw) para que Python resuelva el \u antes del regex;
    # con strings de pyarrow, r"[\u0300-\u036f]" falla ("invalid escape sequence")
    return (serie.str.normalize("NFKD")
                 .str.replace("[\u0300-\u036f]", "", regex=True))


def normalizar_nombre_estacion(serie: pd.Series) -> pd.Series:
    return (
        quitar_acentos(serie)
        .str.replace(r"^\s*\d+\s*-\s*", "", regex=True)  # prefijo '005 - '
        .str.strip()
        .str.upper()
        .str.replace(r"\s+", " ", regex=True)
    )


def normalizar_valores_viajes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["nombre_estacion_origen", "nombre_estacion_destino"]:
        df[col] = normalizar_nombre_estacion(df[col])
    return df


# ---------------------------------------------------------------------
# "Género (usuarios): llevá todas las variantes a los cuatro valores
#  permitidos." (F, M, OTRO, DESCONOCIDO)
# ---------------------------------------------------------------------

MAPEO_GENERO = {
    "F": "F", "FEMALE": "F", "FEMENINO": "F",
    "M": "M", "MALE": "M", "MASCULINO": "M",
    "OTRO": "OTRO", "OTHER": "OTRO", "X": "OTRO",
}


def normalizar_genero(serie: pd.Series) -> pd.Series:
    normalizado = serie.str.strip().str.upper().map(MAPEO_GENERO)
    return normalizado.fillna("DESCONOCIDO").astype("string")


def normalizar_valores_usuarios(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["genero"] = normalizar_genero(df["genero"])
    return df


# =====================================================================
# Paso 5: Controles de calidad y cuarentena
# "Un registro que no cumple alguna regla no se borra: se mueve a la
#  tabla silver/viajes_cuarentena, con una columna motivo. Si falla más
#  de una regla, se guarda solo el primer motivo, en el orden de la tabla."
# =====================================================================

def aplicar_calidad(df: pd.DataFrame):
    """Devuelve (validos, cuarentena). df debe tener índice único."""
    motivo = pd.Series(pd.NA, index=df.index, dtype="string")

    reglas = [
        ("FECHA_INVALIDA",
         df["fecha_hora_inicio"].isna() | df["fecha_hora_fin"].isna()),
        ("ESTACION_NULA",
         df["id_estacion_origen"].isna() | df["id_estacion_destino"].isna()),
        ("FIN_ANTERIOR_A_INICIO",
         df["fecha_hora_fin"] < df["fecha_hora_inicio"]),
        ("DURACION_MAYOR_24H",
         (df["duracion_seg"] > 86400).fillna(False).astype(bool)),  # Int64 con nulos da NA
        ("DUPLICADO",
         df["id_viaje"].duplicated(keep="first")),
    ]
    for nombre, condicion in reglas:
        motivo = motivo.mask(motivo.isna() & condicion, nombre)

    validos = df[motivo.isna()]
    cuarentena = df[motivo.notna()].assign(motivo=motivo[motivo.notna()])
    return validos, cuarentena


# Usuarios: id no nulo y sin duplicados (se queda el de fecha_alta más
# reciente). Las edades menores a 16 o mayores a 90 no se rechazan: se
# reemplazan por nulo (decisión pedida por el enunciado, va a DECISIONES.md).
def aplicar_calidad_usuarios(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["id_usuario"].notna()].copy()
    df = (df.sort_values("fecha_alta", na_position="first")
            .drop_duplicates("id_usuario", keep="last"))
    fuera_de_rango = ((df["edad"] < 16) | (df["edad"] > 90)).fillna(False).astype(bool)
    df.loc[fuera_de_rango, "edad"] = pd.NA
    return df.sort_index()


# =====================================================================
# Paso 6: Guardar y verificar
# "Una forma práctica de verificar el esquema es escribir una función
#  validar_esquema(df, esquema)... Llamala siempre antes de guardar."
# =====================================================================

def validar_esquema(df: pd.DataFrame, esquema: dict) -> None:
    """Lanza un error si las columnas o los tipos no coinciden con el esquema canónico."""
    if list(df.columns) != list(esquema.keys()):
        raise ValueError(f"Columnas distintas.\nObtenidas: {list(df.columns)}\nEsperadas: {list(esquema.keys())}")
    for col, tipo in esquema.items():
        if str(df[col].dtype) != tipo:
            raise ValueError(f"Tipo incorrecto en '{col}': {df[col].dtype} (esperado {tipo})")


def conciliar(filas_bronze: dict, validos: pd.DataFrame, cuarentena: pd.DataFrame) -> None:
    """Conciliación: bronze = silver + cuarentena por año. id_viaje único en silver."""
    for anio, n_bronze in filas_bronze.items():
        n_validos = int((validos["anio_fuente"] == anio).sum())
        n_cuarentena = int((cuarentena["anio_fuente"] == anio).sum())
        print(f"  {anio}: bronze {n_bronze} = silver {n_validos} + cuarentena {n_cuarentena}")
        if n_bronze != n_validos + n_cuarentena:
            raise ValueError(f"No concilia {anio}: se perdieron o sobran registros")
    if not validos["id_viaje"].is_unique:
        raise ValueError("id_viaje no es único en silver/viajes")


def guardar_parquet(df: pd.DataFrame, carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / "data.parquet", index=False)  # siempre el mismo archivo: idempotente


# ---------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------

def reportar_no_convertibles(antes: pd.DataFrame, despues: pd.DataFrame, columnas: list) -> None:
    """Valores que tenían dato y quedaron nulos por la conversión (errors='coerce')."""
    for col in columnas:
        nuevos = despues[col].isna() & antes[col].notna()
        print(f"  {col}: no convertibles = {int(nuevos.sum())} | nulos de origen = {int(antes[col].isna().sum())}")


def procesar_viajes_anio(anio: int):
    bronze = pd.read_parquet(RUTA_BRONZE / "recorridos" / f"anio={anio}" / "data.parquet")
    n_bronze = len(bronze)
    renombrado = renombrar(bronze, anio)
    del bronze
    tipado = convertir_tipos(renombrado, anio)
    print(f"\nViajes {anio}: {n_bronze} filas")
    reportar_no_convertibles(renombrado, tipado, ["fecha_hora_inicio", "fecha_hora_fin", "duracion_seg",
                                                  "id_estacion_origen", "id_estacion_destino"])
    return normalizar_valores_viajes(tipado), n_bronze


def procesar_usuarios_anio(anio: int) -> pd.DataFrame:
    bronze = pd.read_parquet(RUTA_BRONZE / "usuarios" / f"anio={anio}" / "data.parquet")
    renombrado = renombrar_usuarios(bronze, anio)
    tipado = convertir_tipos_usuarios(renombrado, anio)
    print(f"\nUsuarios {anio}: {len(bronze)} filas")
    reportar_no_convertibles(renombrado, tipado, ["fecha_alta", "edad"])
    return normalizar_valores_usuarios(tipado)


def listar_ids_con_varios_nombres(viajes: pd.DataFrame) -> None:
    """Informativo: ids de estación con más de un nombre entre años (se resuelve en gold)."""
    est = viajes[["id_estacion_origen", "nombre_estacion_origen", "anio_fuente"]].drop_duplicates()
    cantidad = est.groupby("id_estacion_origen")["nombre_estacion_origen"].nunique()
    print(f"\nIds de estación con más de un nombre: {int((cantidad > 1).sum())} de {len(cantidad)}")
    print(est[est["id_estacion_origen"].isin(cantidad[cantidad > 1].index)]
          .sort_values(["id_estacion_origen", "anio_fuente"]).head(100).to_string())


def generar_silver() -> None:
    # --- viajes ---
    viajes_por_anio, filas_bronze = [], {}
    for anio in ANIOS:
        viajes, n_bronze = procesar_viajes_anio(anio)
        viajes_por_anio.append(viajes)
        filas_bronze[anio] = n_bronze

    todos = pd.concat(viajes_por_anio, ignore_index=True)   # la regla de duplicados mira los 3 años
    del viajes_por_anio
    validos, cuarentena = aplicar_calidad(todos)
    validos = validos.reset_index(drop=True)
    cuarentena = cuarentena.reset_index(drop=True)

    print("\nCuarentena por año y motivo:")
    print(cuarentena.groupby(["anio_fuente", "motivo"]).size().to_string())
    print("\nConciliación:")
    conciliar(filas_bronze, validos, cuarentena)

    validar_esquema(validos, ESQUEMA_VIAJES)
    validar_esquema(cuarentena, ESQUEMA_CUARENTENA)
    guardar_parquet(validos, RUTA_SILVER / "viajes")
    guardar_parquet(cuarentena, RUTA_SILVER / "viajes_cuarentena")

    # --- usuarios ---
    usuarios = pd.concat([procesar_usuarios_anio(a) for a in ANIOS], ignore_index=True)
    sin_id = int(usuarios["id_usuario"].isna().sum())
    limpios = aplicar_calidad_usuarios(usuarios).reset_index(drop=True)
    print(f"\nUsuarios: {len(usuarios)} filas -> {len(limpios)} "
          f"(sin id descartados: {sin_id}, "
          f"duplicados descartados: {len(usuarios) - sin_id - len(limpios)}, "
          f"edades nulas en el resultado, de origen o fuera de 16-90: {int(limpios['edad'].isna().sum())})")
    validar_esquema(limpios, ESQUEMA_USUARIOS)
    guardar_parquet(limpios, RUTA_SILVER / "usuarios")

    listar_ids_con_varios_nombres(validos)
    print("\nSilver generado en", RUTA_SILVER)


def diagnosticar_silver() -> None:
    """Controles manuales sobre lo ya guardado en data/silver (no forman parte del pipeline)."""
    v = pd.read_parquet(RUTA_SILVER / "viajes" / "data.parquet")
    c = pd.read_parquet(RUTA_SILVER / "viajes_cuarentena" / "data.parquet")
    u = pd.read_parquet(RUTA_SILVER / "usuarios" / "data.parquet")

    # 1) Saltos de línea dentro de los nombres de estación (tiene que dar 0)
    for col in ["nombre_estacion_origen", "nombre_estacion_destino"]:
        print(f"{col} con salto de línea:", int(v[col].str.contains("\n", regex=False).sum()))

    # 2) Viajes marcados como DUPLICADO, junto con la fila original que tiene el mismo id
    dup = c[c["motivo"] == "DUPLICADO"]
    print(f"\nDUPLICADO: {len(dup)} fila(s)")
    todo = pd.concat([v, c], ignore_index=True)
    print(todo[todo["id_viaje"].isin(dup["id_viaje"])].to_string())

    # 3) Viajes con id_usuario que encuentran a su usuario en silver/usuarios
    #    (lo que no cruza se explica en DECISIONES.md: cada archivo de usuarios
    #    trae solo las altas de su año)
    ids_u = set(u["id_usuario"].dropna())
    con_id = v[v["id_usuario"].notna()]
    encontrados = con_id["id_usuario"].isin(ids_u)
    print(f"\nviajes con id_usuario: {len(con_id)} | están en usuarios: {int(encontrados.sum())}")
    print(encontrados.groupby(con_id["anio_fuente"]).mean().round(4).to_string())

    # 4) Años de alta que trae cada archivo de usuarios
    print("\nAños de alta por archivo de usuarios:")
    print(pd.crosstab(u["anio_fuente"], u["fecha_alta"].dt.year))



    b = pd.read_parquet("data/bronze/usuarios/anio=2016/data.parquet")
    print("filas:", len(b), "| ids únicos:", b["id_usuario"].nunique())
    print(b[b.duplicated("id_usuario", keep=False)].sort_values("id_usuario").head(10).to_string())


if __name__ == "__main__":
    generar_silver()
    diagnosticar_silver()