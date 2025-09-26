from fastapi import APIRouter, Depends
from app.services.kotak_client import KotakClient, kotak_client
from app.models.order import Order

router = APIRouter()

@router.get("/holdings")
def get_holdings(client: KotakClient = Depends(lambda: kotak_client)):
    return client.get_holdings()

@router.get("/positions")
def get_positions(client: KotakClient = Depends(lambda: kotak_client)):
    return client.get_positions()

@router.post("/orders")
def place_order(order: Order, client: KotakClient = Depends(lambda: kotak_client)):
    return client.place_order(order.dict())