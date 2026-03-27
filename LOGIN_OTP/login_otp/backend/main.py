import random
import os
import resend
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MySQL connection
DATABASE_URL = "mysql+pymysql://root:princeking%4012351@localhost/login_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Table model
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255))
    password = Column(String(255))

Base.metadata.create_all(bind=engine)

# 🔑 Load Resend API Key from .env file
resend.api_key = os.getenv("RESEND_API_KEY")

otp_storage = {}

# Models
class LoginRequest(BaseModel):
    email: str
    password: str

class VerifyRequest(BaseModel):
    email: str
    otp_code: str

@app.get("/")
def root():
    return {"message": "Server running"}

@app.post("/login")
def login(request: LoginRequest):
    db = SessionLocal()

    user = db.query(User).filter(
        User.email == request.email,
        User.password == request.password
    ).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid login")

    otp = str(random.randint(100000, 999999))
    otp_storage[request.email] = otp

    try:
        resend.Emails.send({
            "from": "onboarding@resend.dev",
            "to": request.email,
            "subject": "OTP Code",
            "html": f"<h2>Your OTP is: {otp}</h2>"
        })
    except Exception:
        pass

    return {"message": "OTP sent"}

@app.post("/verify-otp")
def verify_otp(request: VerifyRequest):
    if otp_storage.get(request.email) == request.otp_code:
        return {"message": "Login success"}
    
    raise HTTPException(status_code=400, detail="Invalid OTP")