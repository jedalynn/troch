from fastapi import FastAPI
from app.routing import find_route

app = FastAPI()

# Allow CORS for frontend
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Welcome to Troch!"}

@app.get("/route")
def get_route(start: str, end: str):
    return find_route(start, end)
