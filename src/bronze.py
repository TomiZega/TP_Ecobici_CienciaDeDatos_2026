"""
bronze.py - Capa Bronze del pipeline Ecobici (Tarea 2)

Copia fiel de data/raw/ a data/bronze/ en Parquet: todos los valores como texto,
con las columnas originales más tres de metadatos (_archivo_origen,
_fecha_ingesta, _anio). Sin limpieza ni conversión de tipos.

Se puede ejecutar solo (python src/bronze.py) o desde main.py (generar_bronze()).
Es idempotente: cada año se escribe siempre en el mismo archivo y lo reemplaza.
"""
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path
from datetime import datetime

RUTA_RAW = Path("data/raw")
RUTA_BRONZE = Path("data/bronze")

# tabla -> {año: nombre del archivo dentro de data/raw/}
ARCHIVOS_RAW = {
    "recorridos": {
        2016: "recorridos-realizados-2016.zip",
        2019: "recorridos-realizados-2019.zip",
        2024: "recorridos-realizados-2024.zip",
    },
    "usuarios": {
        2016: "usuarios-ecobici-2016.csv",
        2019: "usuarios_ecobici_2019.csv",
        2024: "usuarios_ecobici_2024.csv",
    },
}

COLUMNAS_METADATOS = ["_archivo_origen", "_fecha_ingesta", "_anio"]


def ingestar_archivo(ruta: Path, anio: int, destino: Path) -> int:
    df = pd.read_csv(ruta, compression="infer", dtype=str)
    df["_archivo_origen"] = ruta.name
    df["_fecha_ingesta"] = datetime.now().isoformat(timespec="seconds")
    df["_anio"] = str(anio)

    carpeta = destino / f"anio={anio}"
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / "data.parquet", index=False)  # siempre el mismo archivo: idempotente
    return len(df)


def verificar_ingesta(ruta: Path, anio: int, destino: Path, filas_leidas: int) -> None:
    """Cómo verificar que está bien (enunciado): mismas filas, columnas originales + 3 de metadatos."""
    parquet = destino / f"anio={anio}" / "data.parquet"
    filas_bronze = pq.ParquetFile(parquet).metadata.num_rows
    columnas_bronze = pq.read_schema(parquet).names
    # nrows=0: lee solo el encabezado del archivo original
    originales = list(pd.read_csv(ruta, compression="infer", dtype=str, nrows=0).columns)

    if filas_bronze != filas_leidas:
        raise ValueError(f"{ruta.name}: bronze tiene {filas_bronze} filas y se leyeron {filas_leidas}")
    if columnas_bronze != originales + COLUMNAS_METADATOS:
        raise ValueError(f"{ruta.name}: columnas distintas.\n"
                         f"Bronze: {columnas_bronze}\nEsperadas: {originales + COLUMNAS_METADATOS}")


def generar_bronze() -> None:
    for tabla, archivos in ARCHIVOS_RAW.items():
        destino = RUTA_BRONZE / tabla
        for anio, nombre in archivos.items():
            ruta = RUTA_RAW / nombre
            filas = ingestar_archivo(ruta, anio, destino)
            verificar_ingesta(ruta, anio, destino, filas)
            print(f"{tabla} {anio}: {filas} filas ({nombre})")
    print("\nBronze generado en", RUTA_BRONZE)


if __name__ == "__main__":
    generar_bronze()