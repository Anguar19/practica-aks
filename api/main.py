import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Base de datos y tablas verificadas.")
    yield


app = FastAPI(
    title="API de Productos",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def inicio():
    return {
        "mensaje": "API de productos funcionando",
        "documentacion": "/docs",
    }


@app.get("/healthz")
def healthz(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "connected",
        }
    except Exception as error:
        logger.error("Error de conexión con la base de datos: %s", error)

        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible",
        )


@app.get(
    "/api/productos",
    response_model=list[schemas.ProductoRespuesta],
)
def listar_productos(db: Session = Depends(get_db)):
    productos = db.query(models.Producto).all()

    logger.info("Se consultó la lista de productos.")

    return productos


@app.get(
    "/api/productos/{producto_id}",
    response_model=schemas.ProductoRespuesta,
)
def obtener_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    producto = (
        db.query(models.Producto)
        .filter(models.Producto.id == producto_id)
        .first()
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado",
        )

    return producto


@app.post(
    "/api/productos",
    response_model=schemas.ProductoRespuesta,
    status_code=201,
)
def crear_producto(
    datos: schemas.ProductoCrear,
    db: Session = Depends(get_db),
):
    producto = models.Producto(**datos.model_dump())

    db.add(producto)
    db.commit()
    db.refresh(producto)

    logger.info("Producto creado con ID %s", producto.id)

    return producto


@app.put(
    "/api/productos/{producto_id}",
    response_model=schemas.ProductoRespuesta,
)
def actualizar_producto(
    producto_id: int,
    datos: schemas.ProductoActualizar,
    db: Session = Depends(get_db),
):
    producto = (
        db.query(models.Producto)
        .filter(models.Producto.id == producto_id)
        .first()
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado",
        )

    producto.nombre = datos.nombre
    producto.descripcion = datos.descripcion
    producto.precio = datos.precio
    producto.cantidad = datos.cantidad

    db.commit()
    db.refresh(producto)

    logger.info("Producto actualizado con ID %s", producto.id)

    return producto


@app.delete("/api/productos/{producto_id}")
def eliminar_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    producto = (
        db.query(models.Producto)
        .filter(models.Producto.id == producto_id)
        .first()
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado",
        )

    db.delete(producto)
    db.commit()

    logger.info("Producto eliminado con ID %s", producto_id)

    return {
        "mensaje": "Producto eliminado correctamente",
    }