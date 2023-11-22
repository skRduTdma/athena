import uvicorn
from api_routes import init_app
from config import load_config, load_credentials

# Load configuration and credentials
current_config = load_config()["dev_test"]
current_config["openai_api_key"] = load_credentials()["openai_api_key"]

# Initialize the FastAPI app with configuration
app = init_app(current_config)

if __name__ == "__main__":
    uvicorn.run("app:app", port=8000, log_level="debug", reload=True)
