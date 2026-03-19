from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List
from uuid import uuid4
from datetime import date
from database import get_db_connection
# Importamos tus excepciones personalizadas
from exceptions import ProductNotFoundError, ProductAlreadyExistsError

router = APIRouter(prefix="/products", tags=["Productos"])

# --- Modelos de Datos ---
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

# --- Operaciones CRUD con Excepciones Propias ---

@router.get("/", response_model=List[Product])
def get_products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return [dict(p) for p in products]

@router.post("/", response_model=Product, status_code=201)
def create_product(payload: ProductCreate):
    conn = get_db_connection()
    
    # NUEVA VALIDACIÓN: Lanzar ProductAlreadyExistsError si el nombre ya existe
    existing = conn.execute('SELECT id FROM products WHERE name = ?', (payload.name,)).fetchone()
    if existing:
        conn.close()
        raise ProductAlreadyExistsError(payload.name) #
    
    new_id = str(uuid4())
    conn.execute('''
        INSERT INTO products (id, name, price, stock, category, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (new_id, payload.name, payload.price, payload.stock, payload.category, str(payload.created_at)))
    conn.commit()
    conn.close()
    return {"id": new_id, **payload.dict()}

@router.put("/{product_id}", response_model=Product)
def update_product(product_id: str, payload: ProductCreate):
    conn = get_db_connection()
    
    
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        conn.close()
        raise ProductNotFoundError(product_id) #
    
    conn.execute('''
        UPDATE products 
        SET name = ?, price = ?, stock = ?, category = ?, created_at = ?
        WHERE id = ?
    ''', (payload.name, payload.price, payload.stock, payload.category, str(payload.created_at), product_id))
    
    conn.commit()
    conn.close()
    return {"id": product_id, **payload.dict()}

@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: str):
    conn = get_db_connection()
    
    cursor = conn.execute('DELETE FROM products WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()
    
    if cursor.rowcount == 0:
        raise ProductNotFoundError(product_id) #
    return