# Pipeline Ecobici: arquitectura Bronze, Silver y Gold

Pipeline de datos con Python y pandas sobre los viajes del sistema de bicicletas públicas Ecobici
(Ciudad de Buenos Aires), años **2016, 2019 y 2024**. Los datos se organizan en capas:

| Capa | Qué hace | Salida |
|---|---|---|
| **Bronze** | Copia fiel de los archivos originales a Parquet, todo como texto, más tres columnas de metadatos | `data/bronze/` |
| **Silver** | Esquema único, tipos correctos, valores normalizados y controles de calidad (los registros rechazados van a cuarentena) | `data/silver/` |
| **Gold** | Modelo estrella: `fact_viajes`, `dim_fecha`, `dim_estacion` y `dim_usuario` | `data/gold/` |
| **Reportes** | Cinco CSV de resultados | `data/gold/reportes/` |

Las decisiones de diseño, el mapeo de columnas y las diferencias entre años están en [`DECISIONES.md`](DECISIONES.md).

## Requisitos

- **Python** 3.10 o superior (desarrollado y probado con Python 3.14).
- **Librerías:** `pandas` y `pyarrow` (están en `requirements.txt`).

```
pip install -r requirements.txt
```

## Dónde colocar los archivos

Descargá de [Bicicletas Públicas](https://data.buenosaires.gob.ar/dataset/bicicletas-publicas) los recorridos
(ZIP) y los usuarios (versión CSV) de 2016, 2019 y 2024, y guardalos **sin descomprimir ni modificar** en
`data/raw/`, con estos nombres exactos:

```
data/raw/
├── recorridos-realizados-2016.zip
├── recorridos-realizados-2019.zip
├── recorridos-realizados-2024.zip
├── usuarios-ecobici-2016.csv
├── usuarios_ecobici_2019.csv
└── usuarios_ecobici_2024.csv
```

Si los archivos descargados tienen otro nombre, hay que cambiarlo o ajustar el diccionario `ARCHIVOS_RAW`
al principio de `src/bronze.py`.

## Cómo ejecutarlo

Desde la raíz del proyecto:

```
python main.py
```

Esto corre todo el pipeline en orden (bronze → silver → gold → reportes), sin pasos manuales. Si una capa
falla, el pipeline se detiene con el error. Cada capa también puede ejecutarse sola, siempre que la anterior
ya se haya generado:

```
python src/bronze.py
python src/silver.py      # además imprime controles de diagnóstico al final
python src/gold.py
python src/reportes.py
```

Los archivos de recorridos tienen millones de filas (unos 10 millones de viajes entre los tres años) y silver
los carga juntos en memoria, así que conviene tener memoria libre suficiente.

## Estructura del proyecto

```
ecobici-pipeline/
├── data/
│   ├── raw/              ← archivos descargados, sin tocar
│   ├── bronze/           recorridos/anio=AAAA/data.parquet, usuarios/anio=AAAA/data.parquet
│   ├── silver/           viajes/, viajes_cuarentena/, usuarios/
│   └── gold/             fact_viajes/, dim_fecha/, dim_estacion/, dim_usuario/
│       └── reportes/     los cinco CSV
├── src/
│   ├── bronze.py
│   ├── silver.py
│   ├── gold.py
│   └── reportes.py
├── main.py
├── DECISIONES.md
├── README.md
└── requirements.txt
```

## Qué se genera

**Silver**

- `silver/viajes`: viajes válidos, con el esquema canónico.
- `silver/viajes_cuarentena`: viajes rechazados, con la columna `motivo` (`FECHA_INVALIDA`, `ESTACION_NULA`, `FIN_ANTERIOR_A_INICIO`, `DURACION_MAYOR_24H` o `DUPLICADO`).
- `silver/usuarios`: usuarios sin duplicados, con el género normalizado.

**Gold:** `fact_viajes` (una fila por viaje válido) y las dimensiones `dim_fecha`, `dim_estacion` y `dim_usuario`.

**Reportes** (en `data/gold/reportes/`):

1. `viajes_por_mes.csv`
2. `top10_estaciones_por_anio.csv`
3. `duracion_por_rango_y_genero.csv`
4. `viajes_circulares.csv`
5. `calidad_por_anio.csv`

## Idempotencia y verificaciones

- **Idempotente:** cada tabla se escribe siempre en el mismo archivo y lo reemplaza, por lo que ejecutar el pipeline dos veces da el mismo resultado y no se duplican datos.
- **Bronze:** compara la cantidad de filas y las columnas contra el archivo original.
- **Silver:** valida el esquema antes de guardar y verifica que `filas de bronze = filas de silver + filas de cuarentena` para cada año, y que `id_viaje` sea único.
- **Gold:** valida el esquema, que `fact_viajes` tenga las mismas filas que `silver/viajes`, que las claves sean únicas y que todas las claves foráneas existan. Informa cuántos viajes tienen un `id_usuario` que no está en `dim_usuario`.
- **Reportes:** el reporte 5 corta con error si bronze no es igual a silver más cuarentena.

## Entrega

No incluir `data/raw/`, `data/bronze/`, `data/silver/` ni las tablas de `data/gold/` (son pesadas y se regeneran
ejecutando el pipeline). Sí se entregan el código, `README.md`, `DECISIONES.md` y los cinco reportes en
`data/gold/reportes/`.