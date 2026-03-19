# pos_mvp_api/routers.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import List
from uuid import uuid4
from datetime import date

# Importaciones locales
from database import get_db_connection
from exceptions import (
    ProductNotFoundError, 
    ProductAlreadyExistsError, 
    StockInsuficienteError,
    InvalidPriceError,
    DatabaseError
)
from auth import get_current_user

router = APIRouter(prefix="/products", tags=["Productos"])

class Product(BaseModel):
    id: str
    name: str = Field(..., min_length=2, max_length=60)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    category: str
    created_at: date

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=60)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    category: str
    created_at: date


# 1. READ ALL (Abierto - Sin candado de seguridad)
@router.get("/", response_model=List[Product])
def get_all_products():
    """Obtiene la lista completa. Endpoint público."""
    try:
        conn = get_db_connection()
        products = conn.execute('SELECT * FROM products').fetchall()
        conn.close()
        return [dict(p) for p in products]
    except Exception:
        raise DatabaseError("Fallo crítico en la conexión con SQLite.")

# 2. READ ONE (Protegido - Requiere Token)
@router.get("/{product_id}", response_model=Product, dependencies=[Depends(get_current_user)])
def get_one_product(product_id: str):
    """Busca un producto específico. (Protegido)"""
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    conn.close()
    
    if not product:
        raise ProductNotFoundError(product_id)
    return dict(product)

# 3. CREATE (Protegido - Requiere Token)
@router.post("/", response_model=Product, status_code=201, dependencies=[Depends(get_current_user)])
def create_product(payload: ProductCreate):
    """Crea producto. (Protegido)"""
    if payload.price <= 0:
        raise InvalidPriceError(payload.price)

    conn = get_db_connection()
    existing = conn.execute('SELECT id FROM products WHERE name = ?', (payload.name,)).fetchone()
    if existing:
        conn.close()
        raise ProductAlreadyExistsError(payload.name)
    
    new_id = str(uuid4())
    conn.execute('''
        INSERT INTO products (id, name, price, stock, category, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (new_id, payload.name, payload.price, payload.stock, payload.category, str(payload.created_at)))
    conn.commit()
    conn.close()
    return {"id": new_id, **payload.dict()}

# 4. UPDATE (Protegido - Requiere Token)
@router.put("/{product_id}", response_model=Product, dependencies=[Depends(get_current_user)])
def update_product(product_id: str, payload: ProductCreate):
    """Actualiza producto. (Protegido)"""
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        conn.close()
        raise ProductNotFoundError(product_id)
    
    conn.execute('''
        UPDATE products 
        SET name = ?, price = ?, stock = ?, category = ?, created_at = ?
        WHERE id = ?
    ''', (payload.name, payload.price, payload.stock, payload.category, str(payload.created_at), product_id))
    conn.commit()
    conn.close()
    return {"id": product_id, **payload.dict()}

# 5. DELETE (Protegido - Requiere Token)
@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_current_user)])
def delete_product(product_id: str):
    """Elimina producto. (Protegido)"""
    conn = get_db_connection()
    cursor = conn.execute('DELETE FROM products WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()
    
    if cursor.rowcount == 0:
        raise ProductNotFoundError(product_id)
    return

# 6. VENDER (Protegido - Requiere Token)
@router.post("/{product_id}/vender", status_code=200, dependencies=[Depends(get_current_user)])
def vender_producto(product_id: str, cantidad: int):
    """Simula venta. (Protegido)"""
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    
    if not product:
        conn.close()
        raise ProductNotFoundError(product_id)
    
    if product['stock'] < cantidad:
        stock_actual = product['stock']
        nombre_prod = product['name']
        conn.close()
        raise StockInsuficienteError(producto=nombre_prod, stock_actual=stock_actual)
    
    nuevo_stock = product['stock'] - cantidad
    conn.execute('UPDATE products SET stock = ? WHERE id = ?', (nuevo_stock, product_id))
    conn.commit()
    conn.close()
    
    return {"message": "Venta exitosa", "producto": product['name'], "nuevo_stock": nuevo_stock}