"""
main.py - Ejecuta el pipeline Ecobici completo, en orden:
    bronze -> silver -> gold -> reportes

Uso:  python main.py
Los archivos originales tienen que estar en data/raw/ (ver README.md).
Si una capa falla, el pipeline se detiene: no se sigue con datos a medias.
"""
import os
import time
from pathlib import Path

from src import bronze, silver, gold, reportes

RAIZ = Path(__file__).resolve().parent

CAPAS = [
    ("BRONZE", bronze.generar_bronze),
    ("SILVER", silver.generar_silver),
    ("GOLD", gold.generar_gold),
    ("REPORTES", reportes.generar_reportes),
]


def ejecutar_capa(nombre: str, funcion) -> None:
    print(f"\n{'=' * 60}\n{nombre}\n{'=' * 60}")
    inicio = time.time()
    funcion()
    print(f"\n{nombre} terminada en {time.time() - inicio:.1f} s")


def main() -> None:
    os.chdir(RAIZ)   # las rutas data/... son relativas a la raíz del proyecto
    inicio = time.time()
    for nombre, funcion in CAPAS:
        ejecutar_capa(nombre, funcion)
    print(f"\nPipeline completo en {time.time() - inicio:.1f} s")


if __name__ == "__main__":
    main()