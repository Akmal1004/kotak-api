import logging
from fastapi import FastAPI
from app.api.routes import router as api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)

app = FastAPI(
    title="Kotak Securities Trading API",
    description="An automated trading API for Kotak Securities.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Kotak Securities Trading API"}

app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)