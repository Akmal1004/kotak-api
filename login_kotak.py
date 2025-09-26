from neo_api_client import NeoAPI

def initialize_client(consumer_key, consumer_secret, environment='prod'):
    """Initializes the NeoAPI client with credentials."""
    return NeoAPI(
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        environment=environment
    )

def perform_login(client, mobilenumber, password, mpin):
    """Handles the login and 2FA process."""
    try:
        login_response = client.login(mobilenumber=mobilenumber, password=password)
        if "data" in login_response and login_response["data"].get("token"):
            auth_response = client.session_2fa(mpin)
            if "data" in auth_response and auth_response["data"].get("token"):
                return {"status": "success", "message": "Login successful"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    return {"status": "error", "message": "Login failed"}

def get_holdings(client):
    """Fetches user's holdings."""
    try:
        return client.holdings()
    except Exception as e:
        return {"status": "error", "message": str(e)}

def get_positions(client):
    """Fetches user's open positions."""
    try:
        return client.positions()
    except Exception as e:
        return {"status": "error", "message": str(e)}