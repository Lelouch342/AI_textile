from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from controller_new import router
from database import init_db

app = FastAPI(title="Indian Crafts Generator API")

# Initialize database
init_db()

# Include routes
app.include_router(router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (textile images)
data_dir = os.path.join(os.getcwd(), "textile_data")
if os.path.exists(data_dir):
    app.mount("/textile_data", StaticFiles(directory=data_dir), name="textile_data")


@app.get("/")
async def root():
    return {
        "message": "Indian Crafts Generator API",
        "version": "2.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
