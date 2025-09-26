import logging
import os
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from login_kotak import initialize_client, perform_login, get_holdings, get_positions

# Load environment variables from .env file
load_dotenv()

# Basic logging configuration
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Kotak Securities Order and Position Manager",
    description="API for managing trades, positions, and holdings with Kotak Securities.",
    version="1.0.0"
)

# Global variable to hold the client instance
# In a production environment, consider a more robust session management approach.
kotak_client = None

@app.on_event("startup")
def startup_event():
    """
    On application startup, initialize the Kotak client and perform login.
    """
    global kotak_client
    consumer_key = os.getenv("KOTAK_CONSUMER_KEY")
    consumer_secret = os.getenv("KOTAK_CONSUMER_SECRET")
    mobilenumber = os.getenv("MOBILE_NUMBER")
    password = os.getenv("PASSWORD")
    mpin = os.getenv("MPIN")

    if not all([consumer_key, consumer_secret, mobilenumber, password, mpin]):
        logger.error("Missing one or more required environment variables.")
        # This will prevent the app from starting if credentials are not set
        raise RuntimeError("Missing environment variables for Kotak API.")

    kotak_client = initialize_client(consumer_key, consumer_secret)
    logger.info("Kotak client initialized.")

    login_result = perform_login(kotak_client, mobilenumber, password, mpin)
    if login_result["status"] == "error":
        logger.error(f"Failed to login: {login_result['message']}")
        # Depending on the desired behavior, you might want to stop the app
        # or allow it to run in a degraded state.
        kotak_client = None # Ensure client is None if login fails
    else:
        logger.info("Successfully logged into Kotak Neo API.")

def get_client():
    """
    Dependency to get the initialized Kotak client.
    Raises an HTTPException if the client is not available (e.g., login failed).
    """
    if kotak_client is None:
        raise HTTPException(status_code=503, detail="Kotak client not available. Login may have failed on startup.")
    return kotak_client

class OrderPayload(BaseModel):
    """Pydantic model for validating the order request body."""
    buy_or_sell: str
    product_type: str
    quantity: int
    tradingsymbol: str
    price: float
    demat_provider: str
    demat_account: str
    demat_function: str

@app.get("/")
def health_check():
    return {"status": "API is running"}

@app.get("/api/holdings")
def fetch_holdings(client = Depends(get_client)):
    """Fetches the user's current stock holdings."""
    logger.info("Received request for /api/holdings")
    holdings = get_holdings(client)
    if "status" in holdings and holdings["status"] == "error":
        raise HTTPException(status_code=500, detail=holdings["message"])
    return holdings

@app.get("/api/positions")
def fetch_positions(client = Depends(get_client)):
    """Fetches the user's current open positions."""
    logger.info("Received request for /api/positions")
    positions = get_positions(client)
    if "status" in positions and positions["status"] == "error":
        raise HTTPException(status_code=500, detail=positions["message"])
    return positions

@app.post("/api/orders")
def place_order(order: OrderPayload, client = Depends(get_client)):
    """
    Places a new order. The actual order placement logic needs to be implemented
    based on the neo-api-client's specific method and parameters.
    """
    logger.info(f"Received order placement request: {order.dict()}")
    # This is a placeholder for the actual order placement call.
    # You would map the OrderPayload to the parameters required by client.place_order()
    # For example:
    # order_params = {
    #     "t_type": order.buy_or_sell,
    #     "prd": order.product_type,
    #     "qty": order.quantity,
    #     "trdSymbol": order.tradingsymbol,
    #     "prc": order.price,
    #     ... # other required params
    # }
    # try:
    #     order_response = client.place_order(**order_params)
    #     return order_response
    # except Exception as e:
    #     raise HTTPException(status_code=500, detail=str(e))

    # Mocked response for now
    mock_response = {
        "status": "success",
        "message": "Order received (mocked)",
        "order_details": order.dict()
    }
    return mock_response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)