import uvicorn
from api_routes import app

if __name__ == "__main__":
    uvicorn.run("api_routes:app", port=8000, log_level="debug", reload=True)