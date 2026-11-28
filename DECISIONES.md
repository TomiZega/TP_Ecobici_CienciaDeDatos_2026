# DECISIONES

Documento de apoyo del pipeline Ecobici (bronze → silver → gold → reportes).
Contiene (1) la tabla de diferencias entre años de la Tarea 1, (2) los mapeos de columnas y de género,
(3) toda decisión que no está indicada en el enunciado, con una línea que la justifica, y (4) los
números de calidad de la última corrida.

---

## 1. Tarea 1: diferencias entre años

### Recorridos realizados

| Aspecto | 2016 | 2019 | 2024 |
|---|---|---|---|
| Nombre del archivo dentro del ZIP | *(completar)* | *(completar)* | *(completar)* |
| Separador de columnas | `,` | `,` | `,` |
| Nombres de las columnas | `fecha_origen_recorrido`, `fecha_destino_recorrido`, `duracion_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `id_estacion_destino`, `nombre_estacion_destino` | `Id_recorrido`, `fecha_origen_recorrido`, `fecha_destino_recorrido`, `duracion_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `id_estacion_destino`, `nombre_estacion_destino`, `id_usuario` | `id_recorrido`, `fecha_origen_recorrido`, `fecha_destino_recorrido`, `duracion_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `id_estacion_destino`, `nombre_estacion_destino`, `id_usuario` |
| Formato de fecha y hora | `AAAA-MM-DD HH:MM:SS` | `AAAA-MM-DD HH:MM:SS` | `AAAA-MM-DD HH:MM:SS` |
| ¿Trae la duración? ¿En qué unidad? | Sí, como texto con formato de intervalo (`0 days 00:16:29.000000000`), no en segundos | Sí, en segundos, con coma de miles (`2,814`) | Sí, en segundos, como entero (`1355`) |
| ¿Trae id de usuario? | No | Sí, con el sufijo `BAEcobici` (`6243BAEcobici`) | Sí, como decimal (`1039158.0`) |
| ¿Trae id de viaje? | No | Sí (`Id_recorrido`) | Sí (`id_recorrido`) |
| Formato del id de estación | Número (`5`) | Número con sufijo `BAEcobici` (`5BAEcobici`) | Número (`5`) |
| Formato del nombre de estación | `Plaza Italia` | `005 - Plaza Italia` | `005 - Plaza Italia` y `017 - PLAZA ALMAGRO` (mayúsculas mezcladas) |
| Fechas de fin nulas | 93.555 | 0 | 3.379 |
| Id de estación de destino nulo | 0 | 1.760 | 0 |
| Cantidad total de filas | 596.807 | 6.217.004 | 3.559.284 |

Otras diferencias observadas en recorridos:

- En 2016 la duración original **no coincide** con `fin - inicio` en 502.765 de las 503.252 filas que tienen ambas fechas. En 2019 coincide en todas las filas, y en 2024 difiere (más de 1 s) en 8 de 3.555.905.
- En 2016, las filas sin fecha de fin tienen duración cargada.

### Usuarios Ecobici

| Aspecto | 2016 | 2019 | 2024 |
|---|---|---|---|
| Nombre del archivo | `usuarios-ecobici-2016.csv` | `usuarios_ecobici_2019.csv` | `usuarios_ecobici_2024.csv` |
| Separador de columnas | `,` | `,` | `,` |
| Nombres de las columnas | `id_usuario`, `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` | `ID_usuario`, `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` | `id_usuario`, `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` |
| Formato de `fecha_alta` | `dd-mm-aa` (sin hora; la hora va en `hora_alta`) | `AAAA-MM-DD` (hora en `hora_alta`) | `AAAA-MM-DD` (hora en `hora_alta`) |
| Valores de género | `M`, `F` | `MALE`, `FEMALE`, `OTHER` y vacíos (857) | `MALE`, `FEMALE`, `OTHER` |
| Edades nulas | 0 | 765 | 0 |
| Altas que incluye | Solo del año 2016 | Solo del año 2019 | Solo del año 2024 |
| Cantidad total de filas | 39.481 | 83.600 | 197.077 |

---

## 2. Mapeos utilizados

### Columnas de viajes (original → canónica)

| Canónica | 2016 | 2019 | 2024 |
|---|---|---|---|
| `id_viaje` | *(no existe; se genera)* | `Id_recorrido` | `id_recorrido` |
| `fecha_hora_inicio` | `fecha_origen_recorrido` | `fecha_origen_recorrido` | `fecha_origen_recorrido` |
| `fecha_hora_fin` | `fecha_destino_recorrido` | `fecha_destino_recorrido` | `fecha_destino_recorrido` |
| `duracion_seg` | `duracion_recorrido` (se recalcula) | `duracion_recorrido` | `duracion_recorrido` |
| `id_estacion_origen` | `id_estacion_origen` | `id_estacion_origen` | `id_estacion_origen` |
| `nombre_estacion_origen` | `nombre_estacion_origen` | `nombre_estacion_origen` | `nombre_estacion_origen` |
| `id_estacion_destino` | `id_estacion_destino` | `id_estacion_destino` | `id_estacion_destino` |
| `nombre_estacion_destino` | `nombre_estacion_destino` | `nombre_estacion_destino` | `nombre_estacion_destino` |
| `id_usuario` | *(no existe; queda nulo)* | `id_usuario` | `id_usuario` |
| `anio_fuente` | `_anio` | `_anio` | `_anio` |

### Columnas de usuarios (original → canónica)

| Canónica | 2016 | 2019 | 2024 |
|---|---|---|---|
| `id_usuario` | `id_usuario` | `ID_usuario` | `id_usuario` |
| `genero` | `genero_usuario` | `genero_usuario` | `genero_usuario` |
| `edad` | `edad_usuario` | `edad_usuario` | `edad_usuario` |
| `fecha_alta` | `fecha_alta` | `fecha_alta` | `fecha_alta` |
| `anio_fuente` | `_anio` | `_anio` | `_anio` |

### Valores de género

| Valor original | Valor en silver |
|---|---|
| `F`, `FEMALE`, `FEMENINO` | `F` |
| `M`, `MALE`, `MASCULINO` | `M` |
| `OTRO`, `OTHER`, `X` | `OTRO` |
| vacío, nulo o cualquier otro valor | `DESCONOCIDO` |

Antes de mapear se quitan espacios y se pasa a mayúsculas. Los valores realmente presentes en los datos fueron
`M`/`F` (2016), `MALE`/`FEMALE`/`OTHER` y 857 vacíos (2019), `MALE`/`FEMALE`/`OTHER` (2024).

---

## 3. Decisiones no indicadas en el enunciado

### Bronze

- **Cada archivo se lee completo, sin `chunksize`:** el enunciado lo deja como opcional y así el código queda más simple.
- **Verificación automática de la ingesta:** se compara la cantidad de filas y las columnas contra el archivo original para detectar pérdidas sin depender de revisarlo a mano.

### Silver

- **`id_viaje` de 2016 sintético (`2016-00000001`, …):** 2016 no trae id de viaje y la columna debe ser única; se genera por posición dentro del año, con prefijo del año para no chocar con 2019 y 2024. No sirve para detectar duplicados en 2016.
- **`id_usuario` de 2016 queda nulo:** el origen no registra al usuario y el esquema permite nulos.
- **Duración de 2016 recalculada como `fin - inicio`:** la original viene como texto de intervalo y no coincide con las fechas en 502.765 de 503.252 filas; el enunciado indica calcularla cuando el año no la trae en segundos.
- **Duración de 2019 y 2024 convertida de la original:** ya está en segundos y coincide con `fin - inicio`; en 2019 se quita la coma de miles antes de convertir, porque `to_numeric("2,814")` daría nulo sin avisar.
- **Sufijo `BAEcobici` quitado de los ids de estación y de usuario de 2019:** sin eso, casi todo 2019 quedaba con estación nula y ningún viaje encontraba a su usuario.
- **`.0` final quitado de `id_usuario` de 2024:** el origen lo exporta como decimal y no coincidiría con el id de la tabla de usuarios.
- **Formato de fecha explícito por año (con `errors="coerce"`):** se verificó que en los tres años de viajes el formato es `AAAA-MM-DD HH:MM:SS` y que ninguna fecha queda sin interpretar; en `fecha_alta` de 2016 es `dd-mm-aa`.
- **No se incorpora `hora_alta`:** el mapeo de usuarios del enunciado solo asigna `fecha_alta`, así que la alta queda a medianoche.
- **Nombres de estación sin prefijo `NNN - `:** 2019 y 2024 lo traen y 2016 no; sin quitarlo, la misma estación aparecería con nombres distintos.
- **Nombres de estación sin acentos (la `Ñ` pasa a `N`):** el origen es inconsistente (`PACÍFICO` / `PACIFICO`) y el ejemplo del enunciado usa `PACIFICO`.
- **Se agregó `FEMENINO`, `MASCULINO` y `X` al mapeo de género:** son las variantes que da la tabla del enunciado como ejemplo.
- **Nulos de género de 2019 (857) pasan a `DESCONOCIDO`:** es la regla de la tabla del enunciado.
- **Filas sin fecha de fin (93.555 en 2016 y 3.379 en 2024) van a cuarentena:** la regla 1 es estricta y no se reconstruyen fechas para no inventar datos; la duración original de esas filas sigue disponible en bronze.
- **Regla `DUPLICADO` sobre los tres años juntos y sobre todas las filas anteriores:** es lo que hace el código base del enunciado, por lo que una fila ya rechazada por otra regla igual cuenta como "anterior". Hubo 1 duplicado (un viaje de 2024 repetido idéntico, `id_viaje` 22425357).
- **Duraciones iguales a 0 en 2024 (37.618) se conservan en silver:** ninguna regla del enunciado las rechaza.
- **Usuarios sin `id_usuario` se descartan y no hay tabla de cuarentena de usuarios:** el enunciado solo pide `silver/viajes_cuarentena`. En los datos hubo 0 casos.
- **Usuarios repetidos entre archivos (5.231, todos entre 2016 y 2019): se queda el de `fecha_alta` más reciente,** como pide el enunciado. Los pares no parecen ser la misma persona (mismo género en 38,8 %, edades sin relación), por lo que probablemente son ids reutilizados; no se investigó más.
- **Edades fuera de 16–90 pasan a nulo (no se rechazan):** lo pide el enunciado. Quedan 905 edades nulas: 765 de origen (2019) y 140 fuera de rango.
- **Cada año se procesa por separado y luego se juntan:** ahorra memoria; la regla de duplicados necesita ver los tres años a la vez, por eso se concatenan antes de aplicar la calidad.

### Gold

- **`dim_fecha` cubre todos los días entre el primer y el último viaje (3.288 días, del 01/01/2016 al 31/12/2024):** incluye días intermedios sin viajes, porque el enunciado pide una fila por cada día del período.
- **Nombre de `dim_estacion` = el del año más reciente; si hay varios en ese año, el más frecuente (y, en empate, el primero alfabéticamente):** el enunciado fija el año más reciente pero no el desempate.
- **Los nombres nulos de estación solo se usan si no hay otro:** evita que una estación quede sin nombre por una fila vacía.
- **Rango etario con límites inclusivos (16–25, 26–35, 36–50, 51+) y `DESCONOCIDO` si la edad es nula:** el enunciado lista los rangos pero no los límites exactos.
- **`duracion_min` = `duracion_seg / 60` redondeado a un decimal:** como en el ejemplo del enunciado (19,8).
- **Cada tabla gold se guarda en `data/gold/<tabla>/data.parquet`:** misma convención que silver; el enunciado no fija la ubicación.
- **Ids naturales como claves (sin claves sustitutas):** lo indica el enunciado.

### Reportes

- **Año y mes de los reportes 1 a 4 salen de la fecha de inicio del viaje (vía `dim_fecha`);** el reporte 5 usa `anio_fuente` (año del archivo), porque cuenta filas de bronze, silver y cuarentena.
- **Reporte 2 cuenta viajes iniciados (estación de origen); los empates se resuelven por id de estación menor:** el enunciado habla de "viajes iniciados" pero no define el desempate.
- **Reporte 3 solo incluye viajes cuyo usuario está en `dim_usuario`:** los demás no tienen rango etario ni género, y no se inventa una categoría. Quedan fuera 6.623.887 de 10.266.320 viajes (6.120.635 con usuario ausente de `dim_usuario` y 503.252 sin `id_usuario`).
- **Promedios con un decimal y porcentajes con dos:** como en los ejemplos del enunciado.

---

## 4. Resultados de calidad (última corrida)

### Conciliación y cuarentena de viajes

| Año | Filas bronze | Filas silver | Filas cuarentena | % cuarentena |
|---|---|---|---|---|
| 2016 | 596.807 | 503.252 | 93.555 | 15,68 |
| 2019 | 6.217.004 | 6.207.851 | 9.153 | 0,15 |
| 2024 | 3.559.284 | 3.555.217 | 4.067 | 0,11 |

| Año | Motivo | Filas |
|---|---|---|
| 2016 | `FECHA_INVALIDA` | 93.555 |
| 2019 | `ESTACION_NULA` | 1.760 |
| 2019 | `DURACION_MAYOR_24H` | 7.393 |
| 2024 | `FECHA_INVALIDA` | 3.379 |
| 2024 | `DURACION_MAYOR_24H` | 687 |
| 2024 | `DUPLICADO` | 1 |

En 2019 hay 9.048 viajes de más de 24 h, pero solo 7.393 quedan con ese motivo: los otros 1.655 ya fallaron
antes por `ESTACION_NULA`, porque se guarda únicamente el primer motivo según el orden de la tabla.

### Tablas gold

| Tabla | Filas |
|---|---|
| `fact_viajes` | 10.266.320 (igual a `silver/viajes`) |
| `dim_fecha` | 3.288 |
| `dim_estacion` | 532 |
| `dim_usuario` | 314.927 |

### Viajes con `id_usuario` que no aparece en `dim_usuario`

- **503.252** viajes de 2016 no tienen `id_usuario` (el origen no lo registra).
- **6.120.635** viajes tienen `id_usuario` pero ese usuario no está en `dim_usuario`: 4.410.500 de 6.207.851 en 2019 y 1.710.135 de 3.555.217 en 2024.
- **Explicación:** cada archivo de usuarios trae solo las altas de su propio año (se verificó con el año de `fecha_alta` de cada archivo) y el ejercicio usa solo 2016, 2019 y 2024. Un usuario dado de alta en otros años (2017-2018, 2020-2023) no aparece en ninguna tabla, aunque haya hecho viajes en un año cubierto.
- No es un error del pipeline: es una limitación de los datos elegidos.

---

## 5. Limitaciones conocidas

- **Ids de estación con más de un nombre (25 de 532 en silver).** Se resuelven en `dim_estacion` con el nombre más reciente, pero hay tres casos distintos:
  - *Renombres de la misma estación* (ids 2, 16, 26, 44, 47, 49, 81, 98 y 166, por ejemplo `RETIRO` → `RETIRO I`).
  - *Ids que parecen haberse reutilizado para estaciones distintas* (ids 34, 37, 41, 43, 48, 59, 61, 68, 80, 114, 150, 264, 358 y 443, por ejemplo el 68 es `RIVAROLA` en 2016 y `PARQUE SAAVEDRA` desde 2019).
  - *Nombres basura del origen de 2019* (id 1 = `ERRONEA`, id 10 = `KP1808000368`).

  Como `dim_estacion` usa el nombre más reciente, el reporte 2 muestra `ERRONEA` y `KP1808000368` en el top 10 de 2016 (12.600 y 12.377 viajes), cuando esos ids eran `FACULTAD DE DERECHO` y `PUERTO MADERO - UCA`. Los conteos son correctos; solo cambia el rótulo.
- **2016 es el año con peor calidad:** 15,68 % de sus viajes van a cuarentena por no tener fecha de fin, y no tiene `id_usuario`.
- **Cobertura mensual:** `viajes_por_mes.csv` tiene 35 filas (2016 completo y 23 meses entre 2019 y 2024), por lo que algún año no cubre los 12 meses. *(completar: indicar qué meses faltan)*
- **El reporte 3 cubre solo una parte de los viajes** (unos 3,64 millones de 10,27 millones), por lo explicado en la sección 4.