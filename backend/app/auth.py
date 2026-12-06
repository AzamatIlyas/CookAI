"""Password, browser-session and email-delivery helpers for CookAI accounts."""
import base64
import hashlib
import hmac
import os
import secrets
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urlencode

PASSWORD_ITERATIONS = 600_000
SESSION_COOKIE = "cookai_session"
SESSION_DAYS = 7
VERIFICATION_HOURS = 24


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${_b64(salt)}${_b64(digest)}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt_text, digest_text = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.urlsafe_b64decode(salt_text + "=" * (-len(salt_text) % 4))
        expected = base64.urlsafe_b64decode(digest_text + "=" * (-len(digest_text) % 4))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def new_secret() -> str:
    return secrets.token_urlsafe(48)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def email_is_configured() -> bool:
    return bool(os.getenv("MAIL_HOST") and os.getenv("MAIL_FROM"))


def send_verification_email(address: str, token: str) -> None:
    host = os.getenv("MAIL_HOST")
    sender = os.getenv("MAIL_FROM")
    if not host or not sender:
        raise RuntimeError("Email delivery is not configured")
    port = int(os.getenv("MAIL_PORT", "587"))
    app_url = os.getenv("APP_BASE_URL", "http://localhost:5173").rstrip("/")
    verification_url = f"{app_url}/verify-email?{urlencode({'token': token})}"
    message = EmailMessage()
    message["Subject"] = "Confirm your CookAI email"
    message["From"] = sender
    message["To"] = address
    message.set_content(
        "Welcome to CookAI! Confirm your email address by opening this link:\n\n"
        f"{verification_url}\n\n"
        f"This link expires in {VERIFICATION_HOURS} hours and can only be used once."
    )
    context = ssl.create_default_context()
    use_ssl = os.getenv("MAIL_USE_SSL", "false").lower() in {"1", "true", "yes"}
    username = os.getenv("MAIL_USERNAME")
    password = os.getenv("MAIL_PASSWORD")
    try:
        if use_ssl:
            with smtplib.SMTP_SSL(host, port, context=context, timeout=20) as client:
                if username:
                    client.login(username, password or "")
                client.send_message(message)
        else:
            with smtplib.SMTP(host, port, timeout=20) as client:
                client.ehlo()
                if os.getenv("MAIL_STARTTLS", "true").lower() in {"1", "true", "yes"}:
                    client.starttls(context=context)
                    client.ehlo()
                if username:
                    client.login(username, password or "")
                client.send_message(message)
    except (OSError, ValueError, smtplib.SMTPException) as error:
        raise RuntimeError("Email delivery failed") from error
