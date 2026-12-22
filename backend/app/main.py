from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.core.config import settings
from app.routers import admin, competitions, students, voting, results, public
from app.database.session import engine, Base
from app.models.models import Admin, ContactSetting
from app.security.security import get_password_hash
from sqlalchemy.orm import Session

# Database initialization:
# In production on Vercel Serverless, tables and seed data already exist in Supabase.
# Skipping Base.metadata.create_all on every serverless import avoids 2+ seconds of cold-start delay.
import os

if os.getenv("RUN_DB_MIGRATIONS", "false").lower() == "true":
    try:
        Base.metadata.create_all(bind=engine)
        with Session(engine) as db:
            admin_exists = db.query(Admin).first()
            if not admin_exists:
                default_admin = Admin(
                    username="admin",
                    email="admin@sawit.ust.edu",
                    password_hash=get_password_hash("admin123"),
                    is_active=True
                )
                db.add(default_admin)
                db.commit()

            contact_exists = db.query(ContactSetting).first()
            if not contact_exists:
                default_contact = ContactSetting(
                    phone_primary="730116384",
                    phone_secondary="03-200000",
                    whatsapp_number="730116384",
                    whatsapp_channel_url="https://whatsapp.com",
                    email_primary="cdc.hodeidah@ust.edu.ye",
                    facebook_url="https://facebook.com",
                    address="اليمن - الحديدة - جامعة العلوم والتكنولوجيا - فرع الحديدة"
                )
                db.add(default_contact)
                db.commit()
    except Exception as e:
        print(f"Migration check skipped: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(admin.router, prefix=settings.API_V1_STR)
app.include_router(competitions.router, prefix=settings.API_V1_STR)
app.include_router(students.router, prefix=settings.API_V1_STR)
app.include_router(voting.router, prefix=settings.API_V1_STR)
app.include_router(results.router, prefix=settings.API_V1_STR)
app.include_router(public.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "app": "SAWIT | صَوّت",
        "description": "Educational Voting System - CDC & UST",
        "status": "online",
        "version": "1.0.0"
    }

@app.get("/api/health")
def health_check():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "error_type": type(e).__name__,
            "error_detail": str(e).split("\n")[0][:300]
        }
