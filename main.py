from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

# Importaciones de tu proyecto
import routers
import handlers
from exceptions import *
from auth import users_db, verify_password, create_access_token

app = FastAPI(title="API con tokens - César Cruz")

#Genera el Token
@app.post("/token", tags=["Seguridad"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    # Buscar al usuario en la base de datos auth.py
    user = users_db.get(form_data.username)
    
    # Validar usuario y contraseña
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )
    
    # crea el token si esta bien
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

# manejadores de excepciones 
app.add_exception_handler(StockInsuficienteError, handlers.stock_exception_handler)
app.add_exception_handler(ProductNotFoundError, handlers.not_found_handler)
app.add_exception_handler(ProductAlreadyExistsError, handlers.exists_handler)
app.add_exception_handler(InvalidPriceError, handlers.price_handler)
app.add_exception_handler(DatabaseError, handlers.database_handler)

# conexion a las rutas 
app.include_router(routers.router)

#http://127.0.0.1:8001/docs