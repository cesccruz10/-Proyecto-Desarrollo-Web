class ProductException(Exception):
    """Clase base"""
    pass

class StockInsuficienteError(ProductException):
    def __init__(self, producto: str, stock_actual: int):
        self.producto = producto
        self.stock_actual = stock_actual

class ProductNotFoundError(ProductException):
    def __init__(self, product_id: str):
        self.product_id = product_id

class ProductAlreadyExistsError(ProductException):
    def __init__(self, name: str):
        self.name = name

class InvalidPriceError(ProductException):
    def __init__(self, price: float):
        self.price = price

class DatabaseError(ProductException):
    def __init__(self, message: str = "Error interno en la base de datos"):
        self.message = message