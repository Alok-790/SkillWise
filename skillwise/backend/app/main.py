from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.auth import router as auth_router
from app.routes.quiz import router as quiz_router

app = FastAPI(debug=True)

# 🧠 Order matters: Include auth_router early so /token is found by OpenAPI
app.include_router(auth_router)
app.include_router(quiz_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Welcome to SkillWise API"}
