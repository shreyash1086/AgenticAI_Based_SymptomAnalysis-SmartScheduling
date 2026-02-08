import app.auth.init_db

from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI

from app.config.settings import settings
from app.api.chat import router as chat_router
from app.api.input import router as input_router
from app.api.post_consultation import router as post_consultation_router
from app.auth.routes import router as auth_router
from app.api.appointments import router as appointments_router
from app.api.users import router as users_router

from fastapi.middleware.cors import CORSMiddleware
from app.api.verified_records import router as verified_records_router

from app.api import doctor_appointments
from app.api.doctor_signup import router as doctor_signup_router
from app.api.doctor_signin import router as doctor_signin_router





app = FastAPI(
    title=settings.APP_NAME,
    description="Agentic AI-Enabled Multimodal Healthcare Assistant",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Register Routers
# -----------------------------
app.include_router(auth_router)               # 🔐 Auth (signup/login)
app.include_router(chat_router)               # 💬 Chat (LangGraph)
app.include_router(input_router)              # 🎙️ Mock STT / OCR
app.include_router(post_consultation_router)  # 🧾 Doctor report upload
app.include_router(appointments_router)       # 📅 Appointments
app.include_router(users_router)              # 👤 Users

app.include_router(verified_records_router)
app.include_router(doctor_appointments.router, prefix="/doctor", tags=["Doctor"])
app.include_router(doctor_signup_router)
app.include_router(doctor_signin_router)





@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT
    }
