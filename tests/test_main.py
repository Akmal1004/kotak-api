import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

# Mock the settings before they are imported by other modules
from app.config import settings as mock_settings
mock_settings.KOTAK_API_KEY = "test_key"
mock_settings.KOTAK_API_SECRET = "test_secret"
mock_settings.KOTAK_CONSUMER_KEY = "test_consumer_key"
mock_settings.MOBILE_NUMBER = "1234567890"
mock_settings.PASSWORD = "test_password"
mock_settings.MPIN = "1234"


from main import app
from app.services.kotak_client import KotakClient
from neo_api_client import NeoAPI

# Mock KotakClient and its internal NeoAPI client
mock_neo_api = MagicMock(spec=NeoAPI)
mock_kotak_client = MagicMock(spec=KotakClient)
mock_kotak_client.client = mock_neo_api

def get_mock_kotak_client():
    return mock_kotak_client

app.dependency_overrides[KotakClient] = get_mock_kotak_client

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_mocks():
    mock_kotak_client.reset_mock()

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Kotak Securities Trading API"}

def test_get_holdings():
    mock_holdings = {"holdings": [{"symbol": "RELIANCE", "quantity": 10}]}
    mock_kotak_client.get_holdings.return_value = mock_holdings

    response = client.get("/api/holdings")
    assert response.status_code == 200
    assert response.json() == mock_holdings
    mock_kotak_client.get_holdings.assert_called_once()

def test_get_positions():
    mock_positions = {"positions": [{"symbol": "TCS", "quantity": 5, "pnl": 1000}]}
    mock_kotak_client.get_positions.return_value = mock_positions

    response = client.get("/api/positions")
    assert response.status_code == 200
    assert response.json() == mock_positions
    mock_kotak_client.get_positions.assert_called_once()

def test_place_order_success():
    order_payload = {
        "buy_or_sell": "BUY",
        "product_type": "INTRADAY",
        "quantity": 1,
        "tradingsymbol": "INFY",
        "price": 1500.0,
        "demat_provider": "KOTAK",
        "demat_account": "12345",
        "demat_function": "TRADE"
    }
    mock_response = {"status": "success", "order_id": "12345"}
    mock_kotak_client.place_order.return_value = mock_response

    response = client.post("/api/orders", json=order_payload)

    assert response.status_code == 200
    assert response.json() == mock_response
    mock_kotak_client.place_order.assert_called_once_with(order_payload)

def test_place_order_validation_error():
    order_payload = {
        "buy_or_sell": "BUY",
        "product_type": "INTRADAY",
        "quantity": 1,
        # "tradingsymbol": "INFY", # Missing required field
        "price": 1500.0,
        "demat_provider": "KOTAK",
        "demat_account": "12345",
        "demat_function": "TRADE"
    }

    response = client.post("/api/orders", json=order_payload)

    assert response.status_code == 422 # Unprocessable Entity
    mock_kotak_client.place_order.assert_not_called()