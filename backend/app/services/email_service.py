"""
CyberRAT— Email Service
Author: Syed Mubashir Ahmed Hashmi (20089221)

One function, send_email(), used for the 2FA OTP code and the
password-reset link. It supports two ways of sending:

  1. Brevo HTTPS API  (used when BREVO_API_KEY is set)
     - Works on Render. Render's free plan blocks outbound SMTP ports
       (25, 465, 587), but HTTPS (port 443) is allowed.
     - Free plan: 300 emails per day.

  2. SMTP via Flask-Mail  (used when BREVO_API_KEY is empty)
     - e.g. Gmail with an App Password. Works on a local laptop,
       but NOT on Render's free plan.

Returns True if the email was accepted, False on any error.
Errors are printed and logged, never raised, so a mail problem
does not crash the request.
"""

import json
import urllib.error
import urllib.request

from flask import current_app

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def email_provider() -> str:
    """Return which provider will be used: 'brevo' or 'smtp'."""
    return "brevo" if current_app.config.get("BREVO_API_KEY") else "smtp"


def send_email(to: str, subject: str, html: str) -> bool:
    """Send one HTML email. Returns True on success, False on failure."""
    if email_provider() == "brevo":
        return _send_with_brevo(to, subject, html)
    return _send_with_smtp(to, subject, html)


def _send_with_brevo(to: str, subject: str, html: str) -> bool:
    cfg = current_app.config
    payload = {
        "sender": {
            "name":  cfg.get("MAIL_SENDER_NAME", "CyberRAT"),
            "email": cfg.get("MAIL_DEFAULT_SENDER"),
        },
        "to":          [{"email": to}],
        "subject":     subject,
        "htmlContent": html,
    }
    # Create the HTTPS request to Brevo's API
    request = urllib.request.Request(
        BREVO_API_URL,
        data    = json.dumps(payload).encode("utf-8"),
        method  = "POST",
        headers = {
            "api-key":      cfg["BREVO_API_KEY"],
            "accept":       "application/json",
            "content-type": "application/json",
        },
    )
    # Send the request and check the response
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        _report(f"Brevo API error {exc.code} for {to}: {detail}")
    except Exception as exc:
        _report(f"Brevo API request failed for {to}: {exc}")
    return False

  
def _send_with_smtp(to: str, subject: str, html: str) -> bool:
    try:
        from flask_mail import Message
        from app.extensions import mail
    except ImportError:
        _report("Flask-Mail is not installed; cannot send email.")
        return False
    # Check that SMTP is configured (username/password are set)
    cfg = current_app.config
    if not cfg.get("MAIL_USERNAME") or not cfg.get("MAIL_PASSWORD"):
        _report("SMTP is not configured (MAIL_USERNAME / MAIL_PASSWORD are empty).")
        return False

    try:
        message = Message(
            subject    = subject,
            recipients = [to],
            sender     = (cfg.get("MAIL_SENDER_NAME", "CyberRAT"), cfg.get("MAIL_DEFAULT_SENDER")),
            html       = html,
        )
        mail.send(message)
        return True
    except Exception as exc:
        _report(f"SMTP send failed for {to}: {exc}")
        return False


def _report(text: str) -> None:
    print(f"[CyberRAT Email] {text}")
    current_app.logger.error(text)
