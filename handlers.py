from fastapi import Request
from fastapi.responses import JSONResponse
from exceptions import *

async def stock_exception_handler(request: Request, exc: StockInsuficienteError):
    return JSONResponse(
        status_code=400,
        content={
            "code": "INSUFFICIENT_STOCK",
            "message": f"No hay suficiente stock de {exc.producto}. Solo quedan {exc.stock_actual} unidades."
        }
    )

async def not_found_handler(request: Request, exc: ProductNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"code": "NOT_FOUND", "message": f"Producto con ID {exc.product_id} no existe."}
    )

async def exists_handler(request: Request, exc: ProductAlreadyExistsError):
    return JSONResponse(
        status_code=409,
        content={"code": "ALREADY_EXISTS", "message": f"El producto '{exc.name}' ya está registrado."}
    )

async def price_handler(request: Request, exc: InvalidPriceError):
    return JSONResponse(
        status_code=422,
        content={"code": "INVALID_PRICE", "message": f"El precio {exc.price} no es válido. Debe ser mayor a 0."}
    )

async def database_handler(request: Request, exc: DatabaseError):
    return JSONResponse(
        status_code=500,
        content={"code": "DATABASE_ERROR", "message": exc.message}
    )