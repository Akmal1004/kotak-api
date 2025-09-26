from pydantic import BaseModel

class Order(BaseModel):
    buy_or_sell: str
    product_type: str
    quantity: int
    tradingsymbol: str
    price: float
    demat_provider: str
    demat_account: str
    demat_function: str