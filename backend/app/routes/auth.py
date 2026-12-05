import hashlib
import logging
import os
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta
from email.message import EmailMessage
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.deps import get_db
from app.auth.auth_bearer import get_current_user
from app.models.user import User
from app.models.password_reset import PasswordResetToken
from app.schemas.user import PasswordResetComplete, PasswordResetRequest, UserCreate, UserLogin

from app.auth.auth_handler import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/auth", tags=["Auth"])
logger = logging.getLogger(__name__)


def _password_reset_settings():
    host = os.getenv("SMTP_HOST")
    sender = os.getenv("SMTP_FROM")
    frontend_url = os.getenv("FRONTEND_URL")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    use_ssl = os.getenv("SMTP_USE_SSL", "false").lower() == "true"

    if not host or not sender or not frontend_url or bool(username) != bool(password):
        raise HTTPException(
            status_code=503,
            detail="Password reset email is not configured. Please contact support.",
        )

    try:
        port = int(os.getenv("SMTP_PORT", "465" if use_ssl else "587"))
    except ValueError as error:
        raise HTTPException(status_code=503, detail="Password reset email is not configured.") from error

    return host, port, sender, frontend_url.rstrip("/"), username, password, use_ssl


def _send_password_reset_email(to_email: str, reset_url: str, settings):
    host, port, sender, _, username, password, use_ssl = settings
    message = EmailMessage()
    message["Subject"] = "Reset your Baitraze password"
    message["From"] = sender
    message["To"] = to_email
    message.set_content(
        "We received a request to reset your Baitraze password. "
        "Use the link below within 30 minutes to choose a new password. "
        "The link can only be used once.\n\n"
        f"{reset_url}\n\n"
        "If you did not request this, you can ignore this email."
    )

    context = ssl.create_default_context()
    if use_ssl:
        smtp = smtplib.SMTP_SSL(host, port, context=context, timeout=10)
    else:
        smtp = smtplib.SMTP(host, port, timeout=10)

    with smtp:
        smtp.ehlo()
        if not use_ssl and os.getenv("SMTP_STARTTLS", "true").lower() == "true":
            smtp.starttls(context=context)
            smtp.ehlo()
        if username:
            smtp.login(username, password)
        smtp.send_message(message)


# ---------------- SIGNUP ----------------
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    email = user.email.strip().lower()
    name = user.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Name is required")
    if len(user.password.encode("utf-8")) > 72:
        raise HTTPException(status_code=422, detail="Password must be 72 bytes or fewer.")

    # check if user exists
    existing_user = db.query(User).filter(func.lower(User.email) == email).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered")

    # create user
    new_user = User(
        name=name,
        email=email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered") from error
    db.refresh(new_user)

    return {
        "message": "User created successfully",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email
        }
    }


# ---------------- LOGIN ----------------
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    email = user.email.strip().lower()

    db_user = db.query(User).filter(func.lower(User.email) == email).first()

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(
        data={
            "user_id": db_user.id,
            "email": db_user.email
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email
        }
    }


@router.get("/me")
def get_session_user(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db_user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="User not found")
    return {"id": db_user.id, "name": db_user.name, "email": db_user.email}


@router.post("/forgot-password")
def request_password_reset(request: PasswordResetRequest, db: Session = Depends(get_db)):
    settings = _password_reset_settings()
    email = str(request.email).strip().lower()
    db_user = db.query(User).filter(func.lower(User.email) == email).first()

    if db_user:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        reset_record = PasswordResetToken(
            user_id=db_user.id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(minutes=30),
        )
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == db_user.id
        ).delete(synchronize_session=False)
        db.add(reset_record)
        db.commit()

        reset_url = f"{settings[3]}/index.html?reset_token={quote(token)}"
        try:
            _send_password_reset_email(email, reset_url, settings)
        except (OSError, smtplib.SMTPException, ValueError):
            logger.exception("Could not deliver a password reset email")
            db.delete(reset_record)
            db.commit()

    return {"message": "If that email is registered, a password reset link has been sent."}


@router.post("/reset-password")
def reset_password(request: PasswordResetComplete, db: Session = Depends(get_db)):
    if len(request.new_password.encode("utf-8")) > 72:
        raise HTTPException(status_code=422, detail="Password must be 72 bytes or fewer.")

    token_hash = hashlib.sha256(request.token.encode("utf-8")).hexdigest()
    reset_record = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_hash
    ).first()

    if not reset_record or reset_record.expires_at <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired.")

    db_user = db.query(User).filter(User.id == reset_record.user_id).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired.")

    db_user.password = hash_password(request.new_password)
    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == db_user.id
    ).delete(synchronize_session=False)
    db.commit()

    return {"message": "Password updated. You can now sign in."}