from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import ai_assistant, auth, tasks

app = FastAPI(
    title="TeamWork Assistant API",
    description="API for TeamWork Assistant application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
app.include_router(ai_assistant.router)  

@app.get("/")
async def root():
    return {"message": "Welcome to TeamWork Assistant API"}
