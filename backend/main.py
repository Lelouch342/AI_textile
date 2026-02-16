from fastapi import FastAPI
from controller import router
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI()

# Include routes
app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

data_dir = os.path.join(os.getcwd(), "textile_data")
app.mount("/textile_data", StaticFiles(directory=data_dir), name="textile_data")