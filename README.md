# API REST Chinook con FastAPI y SQLite

Proyecto de práctica para construir una **API REST** con **FastAPI** usando la base de datos de ejemplo **Chinook** (`chinook.db`) en **SQLite**.

Este proyecto fue realizado como parte de una clase del **Bootcamp Fullstack Python** del profesor **Carlos García**.

La idea del ejercicio es repetir el flujo típico de un endpoint:
1) Definir la ruta (`@app.get(...)`)
2) Abrir conexión a la BD
3) Ejecutar SQL
4) Leer resultados (`fetchall()` / `fetchone()`)
5) Cerrar conexión
6) Retornar `dict` / `list[dict]` (JSON)

## Requisitos

- Python 3.10+
- PowerShell (Windows)

## Estructura

- `main.py` → API FastAPI
- `chinook.db` → base de datos SQLite (Chinook)
- `requirements.txt` → dependencias

## Crear y activar entorno virtual

```powershell
python -m venv env_fast
.\env_fast\Scripts\Activate.ps1
```

## Instalar dependencias

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecutar la API

Desde esta misma carpeta (donde está `main.py` y `chinook.db`):

```powershell
uvicorn main:app --reload
```

Documentación automática (Swagger UI):
- `http://127.0.0.1:8000/docs`

## Endpoints

### Chinook (SQLite)

- `GET /` → Mensaje de estado.
- `GET /artists` → Lista artistas.
- `GET /artists/{artist_id}` → Artista por ID (404 si no existe).
- `GET /tracks?limit=10` → Lista tracks con límite (1–50).
- `GET /tracks/search?texto=love` → Busca tracks por nombre (LIKE).
- `GET /albums` → Lista los **primeros 15** álbumes.
- `GET /albums/{album_id}` → Álbum por ID (404 si no existe).
- `GET /customers` → Muestra **10** clientes (solo `nombre`, `apellido`, `correo`).
- `GET /customers/{customer_id}` → Cliente por ID (404 si no existe).

### Productos (tabla local)

> Estos endpoints usan una tabla `productos` creada automáticamente si no existe.

- `POST /productos` → Crea un producto (`nombre`, `precio`, `stock`).
- `GET /products` → Lista productos (`id`, `nombre`, `precio`, `stock`).

## Notas importantes (para que no falle)

- `main.py` usa `DB_PATH = "chinook.db"` (ruta relativa).
  - Al ejecutar Uvicorn, debes estar parado en la carpeta donde está `chinook.db`.
- En consultas con parámetros se usa `?` (por ejemplo `WHERE AlbumId = ?`) para evitar inyección SQL.

## Créditos (base de datos Chinook)

- Base de datos de ejemplo descargada desde: `https://www.sqlitetutorial.net/sqlite-sample-database/`
