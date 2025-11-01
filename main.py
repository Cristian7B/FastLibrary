"""
El objetivo de la sesión será crear una API simple usando FastAPI que simule una libreria.
Para esto debemos tener en cuenta varios elementos:
1. Definir los modelos de datos para los libros (título, autor, año de publicación, etc.).
2. Crear rutas para las operaciones CRUD (Crear, Leer, Actualizar, Eliminar) de los libros.
3. Implementar la lógica para manejar las solicitudes y respuestas.
4. Probar la API para asegurarnos de que funciona correctamente.
5. Tener en cuenta la documentación automática que FastAPI proporciona.
6. Considerar los conceptos que estaremos trabajando con nuestro aplicativo, tales como:
    - Rutas y métodos HTTP
    - Modelos de datos con Pydantic
    - Uso de dependencias
    - CORS
    - BackgroundTasks
"""
import asyncio
from datetime import datetime
from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(
    title="API Tienda de Libros",
    description="API educativa para aprender FastAPI",
)

# Configuración de CORS (Cross-Origin Resource Sharing)
# CORS es un mecanismo que permite controlar qué dominios pueden acceder a los recursos de la API.
# Con allow_origins se especifican los dominios permitidos
# Con allow_credentials se indica si se permiten cookies y credenciales
# Con allow_methods se especifican los métodos HTTP permitidos
# Con allow_headers se especifican los encabezados permitidos
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definición de los modelos de la API
# Un modelo es una representación estructurada de los datos que se utilizan en la API.
# Estos modelos definen la forma y las reglas de validación para los datos que se envían
# en las solicitudes y respuestas de la API.
class Libro(BaseModel):
    # Con Field, definimos una serie de reglas que deberá tener el campo. Además de el tipo
    # que es definido antes (str)
    titulo: str = Field(..., min_length = 1, max_length = 200)
    autor: str = Field(..., min_length = 0, max_length = 200)
    precio: float = Field(default = 0, ge = 0)
    stock: int = Field(default = 0, ge = 0)
    # Les decimos a Pydantic que descripción será un str o None, pero no otro tipo de dato
    descripcion: Optional[str] = None

    # Es la clase que nos permitirá configurar el comportamiento de la clase padre. En
    # nuestro caso nos permitirá poner un ejemplo de respuesta para la documentación automática
    # de FastAPI
    class Config:
        json_schema_extra = {
            "example": {
                "titulo": "Cien años de soledad",
                "autor": "Gabriel García Márquez",
                "precio": 45.99,
                "stock": 10,
                "descripcion": "Una obra maestra del realismo mágico"
            }
        }

class LibroCompleto(Libro):
    id: int
    fechaEntregado: str

class Usuario(BaseModel):
    nombre: str
    email: str
    telefono: str

class Compra(BaseModel):
    libro_id: int
    usuario_id: int
    cantidad: int = Field(..., gt=0)


# Simulamos una base de datos con listas y diccionarios
libros_db = [
    {
        "id": 1,
        "titulo": "El Principito",
        "autor": "Antoine de Saint-Exupéry",
        "precio": 25.50,
        "stock": 15,
        "descripcion": "Un clásico de la literatura",
        "fecha_agregado": "2024-01-15"
    },
    {
        "id": 2,
        "titulo": "1984",
        "autor": "George Orwell",
        "precio": 32.99,
        "stock": 8,
        "descripcion": "Distopía sobre totalitarismo",
        "fecha_agregado": "2024-02-20"
    },
    {
        "id": 3,
        "titulo": "Sapiens",
        "autor": "Yuval Noah Harari",
        "precio": 55.00,
        "stock": 20,
        "descripcion": "De animales a dioses",
        "fecha_agregado": "2024-03-10"
    }
]

usuarios_db = [
    {"id": 1, "nombre": "Ana García", "email": "ana@example.com", "edad": 28},
    {"id": 2, "nombre": "Carlos López", "email": "carlos@example.com", "edad": 35}
]

# Simulamos una base de datos de compras
compras_db = []

# Debido a la simulación de la base de datos, necesitamos llevar un conteo o control de los IDs.
# Si la db fuera real, la base de datos se encargaría de asignar estos IDs automáticamente
siguiente_libro_id = 4
siguiente_usuario_id = 3
siguiente_compra_id = 1

# Funciones auxiliares para buscar libros y usuarios por ID
def buscarLibroPorId(id: int):
    for libro in libros_db:
        if libro["id"] == id:
            return libro
    
    return None

def buscarUsuarioPorId(id: int):
    for usuario in usuarios_db:
        if usuario["id"] == id:
            return usuario
    
    return None

async def enviarCorreo(email: str, detalle: str):
    print("Preparando email")
    asyncio.sleep(2)
    print("Email enviado")



# ENDPOINTS
# ---------------------------------------------
@app.get("/", tags=["General"])
async def root():
    """
    ENDPOINT raíz - Información de bienvenida
    """
    return {
        "mensaje": "Bienvenido a la API de Tienda de Libros",
        "version": "1.0.0",
        "endpoints_disponibles": {
            "docs": "/docs",
            "libros": "/libros",
            "usuarios": "/usuarios",
            "estadisticas": "/estadisticas"
        }
    }


# ---------------------------------------------
@app.get("/libros", response_model=List[LibroCompleto], tags=["Libros"])
async def obtener_libros(
    skip: int = Query(0, ge=0, description="Cuántos libros saltar"),
    limit: int = Query(10, ge=1, le=100, description="Máximo de libros a devolver"),
    autor: Optional[str] = Query(None, description="Filtrar por autor"),
    precio_max: Optional[float] = Query(None, gt=0, description="Precio máximo")
):
    """
    VERBO GET + PARÁMETROS QUERY
    
    Obtiene lista de libros con paginación y filtros opcionales
    
    Ejemplos:
    - /libros
    - /libros?skip=0&limit=5
    - /libros?autor=George%20Orwell
    - /libros?precio_max=40
    """
    
    libros_filtrados = libros_db.copy()
    
    if autor:
        libros_filtrados = [
            libro for libro in libros_filtrados 
            if autor.lower() in libro["autor"].lower()
        ]
    
    if precio_max:
        libros_filtrados = [
            libro for libro in libros_filtrados 
            if libro["precio"] <= precio_max
        ]
    
    return libros_filtrados[skip : skip + limit]


# ---------------------------------------------
@app.get("/libros/{libro_id}", response_model=LibroCompleto, tags=["Libros"])
async def obtener_libro(libro_id: int):
    """
    VERBO GET + PARÁMETRO DE RUTA
    
    Obtiene un libro específico por su ID
    
    Ejemplo: /libros/1
    """
    libro = buscarLibroPorId(libro_id)
    
    if not libro:
        raise HTTPException(
            status_code=404,
            detail=f"Libro con ID {libro_id} no encontrado"
        )
    
    return libro


# ---------------------------------------------
@app.post("/libros", response_model=LibroCompleto, status_code=201, tags=["Libros"])
async def crear_libro(libro: Libro):
    """
    VERBO POST + REQUEST BODY
    
    Crea un nuevo libro en la tienda
    
    El cuerpo de la petición debe ser JSON con los datos del libro
    """
    global siguiente_libro_id
    
    nuevo_libro = {
        "id": siguiente_libro_id,
        **libro.model_dump(),
        "fecha_agregado": datetime.now().strftime("%Y-%m-%d")
    }
    
    libros_db.append(nuevo_libro)
    siguiente_libro_id += 1
    
    return nuevo_libro


# ---------------------------------------------
@app.put("/libros/{libro_id}", response_model=LibroCompleto, tags=["Libros"])
async def actualizar_libro(libro_id: int, libro_actualizado: Libro):
    """
    VERBO PUT + PARÁMETRO DE RUTA + REQUEST BODY
    
    Actualiza COMPLETAMENTE un libro existente
    """
    libro = buscarLibroPorId(libro_id)
    
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    # Actualizar todos los campos
    libro.update({
        "titulo": libro_actualizado.titulo,
        "autor": libro_actualizado.autor,
        "precio": libro_actualizado.precio,
        "stock": libro_actualizado.stock,
        "descripcion": libro_actualizado.descripcion
    })
    
    return libro    


# ---------------------------------------------
@app.delete("/libros/{libro_id}", tags=["Libros"])
async def eliminar_libro(libro_id: int):
    """
    VERBO DELETE + PARÁMETRO DE RUTA
    
    Elimina un libro de la tienda
    """
    libro = buscarLibroPorId(libro_id)
    
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    libros_db.remove(libro)
    
    return {
        "mensaje": "Libro eliminado exitosamente",
        "libro_eliminado": libro
    }


# ---------------------------------------------
@app.post("/compras", status_code=201, tags=["Compras"])
async def realizar_compra(
    compra: Compra,
    background_tasks: BackgroundTasks
):
    """
    BACKGROUND TASKS + ASINCRONÍA
    
    Registra una compra y envía email de confirmación en segundo plano
    """
    global siguiente_compra_id
    
    libro = buscarLibroPorId(compra.libro_id)
    usuario = buscarUsuarioPorId(compra.usuario_id)
    
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if libro["stock"] < compra.cantidad:
        raise HTTPException(
            status_code=400,
            detail=f"Stock insuficiente. Disponible: {libro['stock']}"
        )
    
    total = libro["precio"] * compra.cantidad
    
    nueva_compra = {
        "id": siguiente_compra_id,
        "libro_id": compra.libro_id,
        "usuario_id": compra.usuario_id,
        "cantidad": compra.cantidad,
        "total": total,
        "fecha": datetime.now().isoformat()
    }
    
    compras_db.append(nueva_compra)
    siguiente_compra_id += 1
    
    libro["stock"] -= compra.cantidad
    
    detalle = f"Compra confirmada: {compra.cantidad}x {libro['titulo']} - Total: ${total:.2f}"
    background_tasks.add_task(
        enviarCorreo,
        usuario["email"],
        detalle
    )
    
    return {
        "mensaje": "Compra realizada exitosamente",
        "compra": nueva_compra,
        "stock_restante": libro["stock"],
        "nota": "Recibirás un email de confirmación"
    }

# ---------------------------------------------
@app.get("/compras", tags=["Compras"])
async def obtener_compras():
    """Obtiene historial de todas las compras"""
    return compras_db



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)