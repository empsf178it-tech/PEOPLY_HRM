import json
import logging
import os
import threading
import urllib.request
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def _send_via_webhook(webhook_url, subject, message, recipients):
    payload = json.dumps({
        'to': ','.join(recipients),
        'subject': subject,
        'body': message,
    }).encode('utf-8')
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 400:
            raise RuntimeError(f'Email webhook returned HTTP {resp.status}')


def _send_via_brevo(api_key, subject, message, recipients):
    sender_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'empsf178it@gmail.com')
    payload = json.dumps({
        'sender': {'name': 'PEOPLY HRMS', 'email': sender_email},
        'to': [{'email': r} for r in recipients],
        'subject': subject,
        'textContent': message,
    }).encode('utf-8')
    req = urllib.request.Request(
        'https://api.brevo.com/v3/smtp/email',
        data=payload,
        headers={
            'accept': 'application/json',
            'api-key': api_key,
            'content-type': 'application/json',
        },
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 400:
            raise RuntimeError(f'Brevo API returned HTTP {resp.status}')


def _deliver_one(subject, message, recipients, webhook_url, brevo_key):
    try:
        if 'locmem' in settings.EMAIL_BACKEND:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )
        elif webhook_url:
            _send_via_webhook(webhook_url, subject, message, recipients)
        elif brevo_key:
            _send_via_brevo(brevo_key, subject, message, recipients)
        else:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )
    except Exception:
        logger.exception('Failed to send email (%s) to %s', subject, recipients)


def send_peoply_email(subject, message, recipient_list, async_send=True):
    """Send email via Google Apps Script webhook, Brevo HTTPS API, or Django SMTP."""
    send_peoply_email_batch([(subject, message, recipient_list)], async_send=async_send)


def send_peoply_email_batch(items, async_send=True):
    """Send one or more (subject, message, recipient_list) emails sequentially."""
    prepared = []
    for subject, message, recipient_list in items:
        recipients = [email for email in dict.fromkeys(recipient_list) if email]
        if recipients:
            prepared.append((subject, message, recipients))
    if not prepared:
        return

    webhook_url = os.getenv('EMAIL_WEBHOOK_URL', '').strip()
    brevo_key = os.getenv('BREVO_API_KEY', '').strip()

    def _deliver_all():
        for subject, message, recipients in prepared:
            _deliver_one(subject, message, recipients, webhook_url, brevo_key)

    if not async_send or 'locmem' in settings.EMAIL_BACKEND:
        _deliver_all()
    else:
        threading.Thread(target=_deliver_all, daemon=True).start()
