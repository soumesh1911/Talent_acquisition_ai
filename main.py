import uvicorn
from fastapi import FastAPI
from backend.api import router as api_router
from config import validate

# Print configuration status at startup
validate()

app = FastAPI(title="Talent Acquisition AI API")

# Include our API router
app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Talent Acquisition AI backend is running. Go to /docs for Swagger UI."}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
