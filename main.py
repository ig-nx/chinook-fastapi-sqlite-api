from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel # pip install pydantic
import sqlite3


# Definimos un modelo de datos para el producto que se usará en el endpoint POST.
class Producto(BaseModel):
    nombre: str
    precio: float
    stock: int

# Consulta con pip freeze el comando es: pip freeze > requirements.txt

# Mantengo tu forma original: ruta relativa (el archivo chinook.db debe estar
# en la misma carpeta desde donde ejecutas uvicorn).
DB_PATH = "chinook.db"

app = FastAPI() # Instancia de FastAPI para definir rutas y lógica de la API.


def obtener_conexion():
    """
    Abre conexión a SQLite y permite obtener filas como diccionarios.

    - row_factory = sqlite3.Row -> cada fila se puede convertir con dict(fila)
      y FastAPI lo devuelve como JSON.
    """
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    return conexion



def crear_tabla_productos():
    """
    Crea la tabla 'productos' si no existe. Esto es solo para el ejemplo del
    endpoint POST, no forma parte de los endpoints GET que pedía el reto.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL
        )
        """
    )
    conexion.commit()
    conexion.close()

# Llamamos a esta función al iniciar la aplicación para asegurarnos de que la tabla exista.
crear_tabla_productos()
@app.get("/")
def inicio():
    return {"mensaje": "API REST con FastAPI funcionando correctamente"}


@app.get("/artists")
def listar_artistas():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT ArtistId, Name FROM artists")
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]


@app.get("/artists/{artist_id}")
def obtener_artista(artist_id: int):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    # Usamos ? para pasar el parámetro de forma segura (evita SQL injection).
    cursor.execute("SELECT ArtistId, Name FROM artists WHERE ArtistId = ?", (artist_id,))

    # fetchone() devuelve 1 fila o None si no encuentra resultados.
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        raise HTTPException(status_code=404, detail="Artista no encontrado")
    return dict(fila)


@app.get("/tracks")
def listar_tracks(limit: int = Query(default=10, ge=1, le=50)):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM tracks LIMIT ?", (limit,))
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]


@app.get("/tracks/search")
def buscar_tracks(texto: str = Query(..., min_length=1)):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM tracks WHERE Name LIKE ?", (f"%{texto}%",))
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]


# ==========================================================
# NUEVO (lo que pedía la imagen): 4 endpoints del reto
# ==========================================================
# Recuerda el flujo:
# 1) Define ruta
# 2) Abre conexión
# 3) Ejecuta SQL
# 4) Lee resultados (fetchall/fetchone)
# 5) Cierra conexión
# 6) Retorna dict / lista[dict]


@app.get("/albums")
def listar_albums():
    """
    1) GET /albums -> Listar los primeros 15 álbumes.

    "Primeros" = los de menor AlbumId.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT AlbumId, Title, ArtistId FROM albums ORDER BY AlbumId LIMIT 15"
    )
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]


@app.get("/albums/{album_id}")
def obtener_album(album_id: int):
    """
    2) GET /albums/{album_id} -> Mostrar un álbum específico por su ID.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT AlbumId, Title, ArtistId FROM albums WHERE AlbumId = ?",
        (album_id,),
    )
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        raise HTTPException(status_code=404, detail="Álbum no encontrado")
    return dict(fila)


@app.get("/customers")
def listar_customers():
    """
    3) GET /customers -> Mostrar 10 clientes (solo campos: nombre, apellido, correo).

    En la BD Chinook, esas columnas son:
    - FirstName (nombre)
    - LastName  (apellido)
    - Email     (correo)

    Usamos alias (AS) para devolver exactamente esos nombres en el JSON.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        """
        SELECT
            FirstName AS nombre,
            LastName  AS apellido,
            Email     AS correo
        FROM customers
        ORDER BY CustomerId
        LIMIT 10
        """
    )
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]


@app.get("/customers/{customer_id}")
def obtener_customer(customer_id: int):
    """
    4) GET /customers/{customer_id} -> Buscar un cliente específico por ID.

    Aquí devuelvo toda la fila del cliente (todos sus campos) para que sea útil.
    Si prefieres devolver solo nombre/apellido/correo, lo ajusto.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM customers WHERE CustomerId = ?", (customer_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return dict(fila)


# SIGUIENTE IMPLEMENTACION ES POST

@app.post("/productos")
def crear_producto(producto: Producto):
    crear_tabla_productos()  # Aseguramos que la tabla exista antes de insertar.

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO productos (nombre, precio, stock) VALUES (?, ?, ?)",
        (producto.nombre, producto.precio, producto.stock),
    )

    conexion.commit()
    nuevo_id = cursor.lastrowid  # ID del producto recién creado (opcional).
    conexion.close()
    return {
        "mensaje": "Producto creado exitosamente",
        "id": nuevo_id,
        "producto": producto.dict()  # Devuelve los datos del producto creado.
    } # dict esta tachado porque es un método de Pydantic, pero funciona igual.



#GET /products -> Listar todos los productos (id, nombre, precio, stock).

@app.get("/products")
def listar_productos():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos")
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]

# Implementando PUT /products/{product_id} -> Actualizar un producto existente por ID.

@app.put("/products/{product_id}")
def actualizar_producto(product_id: int, producto: Producto):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Verificar si el producto existe antes de actualizar.
    cursor.execute("SELECT * FROM productos WHERE id = ?", (product_id,))
    existente = cursor.fetchone()
    if existente is None:
        conexion.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    # Actualizar el producto con los nuevos datos.
    cursor.execute(
        """
        UPDATE productos
        SET nombre = ?, precio = ?, stock = ?
        WHERE id = ?
        """,
        (producto.nombre, producto.precio, producto.stock, product_id),
    )

    conexion.commit()
    conexion.close()
    return {
        "mensaje": "Producto actualizado exitosamente",
        "id": product_id,
        "producto": producto.dict()  # Devuelve los datos del producto actualizado.
    }


# Implementando DELETE /products/{product_id} -> Eliminar un producto por ID.
@app.delete("/products/{product_id}")
def eliminar_producto(product_id: int):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Verificar si el producto existe antes de eliminar.
    cursor.execute("SELECT * FROM productos WHERE id = ?", (product_id,))
    existente = cursor.fetchone()
    if existente is None:
        conexion.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    # Eliminar el producto.
    cursor.execute("DELETE FROM productos WHERE id = ?", (product_id,)) # Lleva una coma porque es una tupla de un solo elemento, si no, lo interpreta como un valor simple y da error.
    conexion.commit()
    conexion.close()
    return {
        "mensaje": "Producto eliminado exitosamente",
        "id": product_id
    }

# Para ejecutar la API, usa el comando:
# uvicorn main:app --reload
# Esto asume que tu archivo se llama main.py y que la instancia de FastAPI se llama app. El flag --reload es útil durante el desarrollo para que la API se reinicie automáticamente al guardar cambios.