import html
import json
import logging
import os
import threading
import urllib.request
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

PORTAL_URL = os.getenv('PEOPLY_PORTAL_URL', 'https://empsf178it-tech.github.io/PEOPLY_HRM/')
LOGO_URL = os.getenv('PEOPLY_LOGO_URL', 'https://empsf178it-tech.github.io/PEOPLY_HRM/frontend/assets/images/peoply-logo.png')


def build_premium_email_html(
    title,
    greeting,
    intro,
    details=None,
    otp_code=None,
    cta_label='Open PEOPLY Portal',
    cta_url=PORTAL_URL,
    footer_note='This is an automated message from PEOPLY HRMS.',
):
    """Render a clean, inline-styled branded PEOPLY HTML email."""
    esc = html.escape
    rows_html = ''
    if details:
        cells = ''.join(
            f'<tr>'
            f'<td style="padding:9px 12px;border-bottom:1px solid #F5EFE6;color:#78716C;font-size:13px;width:42%;">{esc(k)}</td>'
            f'<td style="padding:9px 12px;border-bottom:1px solid #F5EFE6;color:#1C1917;font-size:13px;font-weight:600;">{esc(v)}</td>'
            f'</tr>'
            for k, v in details
            if v not in (None, '')
        )
        rows_html = (
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
            f'style="margin:18px 0;background:#FFFBF7;border:1px solid #FED7AA;border-radius:10px;border-collapse:separate;overflow:hidden;">'
            f'{cells}</table>'
        )

    otp_html = ''
    if otp_code:
        otp_html = (
            f'<div style="margin:20px 0;padding:18px;text-align:center;background:#FFF7ED;'
            f'border:1px dashed #FF6B00;border-radius:10px;">'
            f'<div style="font-size:11px;text-transform:uppercase;letter-spacing:1.2px;color:#9A3412;font-weight:700;margin-bottom:6px;">One-Time Verification Code</div>'
            f'<div style="font-size:30px;font-weight:800;letter-spacing:8px;color:#1C1917;font-family:Consolas,monospace;">{esc(otp_code)}</div>'
            f'<div style="font-size:12px;color:#78716C;margin-top:6px;">Valid for 15 minutes</div>'
            f'</div>'
        )

    cta_html = ''
    if cta_label and cta_url:
        cta_html = (
            f'<div style="margin:24px 0 8px;text-align:center;">'
            f'<a href="{esc(cta_url)}" style="display:inline-block;background:#FF6B00;color:#FFFFFF;'
            f'text-decoration:none;font-weight:600;font-size:14px;padding:11px 26px;border-radius:8px;">'
            f'{esc(cta_label)}</a></div>'
        )

    return (
        '<!DOCTYPE html><html><body style="margin:0;padding:0;background:#FFF7ED;font-family:Segoe UI,Arial,sans-serif;color:#1C1917;">'
        '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="padding:28px 14px;">'
        '<tr><td align="center">'
        '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
        'style="max-width:560px;background:#FFFFFF;border:1px solid #FED7AA;border-radius:14px;overflow:hidden;box-shadow:0 6px 20px rgba(28,25,23,0.06);">'
        '<tr><td align="center" style="background:linear-gradient(135deg,#FF6B00,#EA580C);padding:20px 26px;text-align:center;">'
        '<table role="presentation" cellspacing="0" cellpadding="0" style="margin:0 auto;"><tr>'
        f'<td style="padding-right:12px;vertical-align:middle;"><img src="{esc(LOGO_URL)}" width="40" height="40" alt="PEOPLY" style="display:block;border-radius:10px;background:#FFFFFF;"></td>'
        '<td style="vertical-align:middle;text-align:left;">'
        '<div style="font-size:18px;font-weight:800;letter-spacing:1px;color:#FFFFFF;line-height:1.15;">PEOPLY</div>'
        '<div style="font-size:11px;color:#FFEDD5;letter-spacing:0.5px;margin-top:2px;">People. Work. Growth.</div>'
        '</td></tr></table>'
        '</td></tr>'
        '<tr><td style="padding:26px;">'
        f'<h2 style="margin:0 0 12px;font-size:19px;color:#1C1917;">{esc(title)}</h2>'
        f'<p style="margin:0 0 10px;font-size:14px;color:#1C1917;">{esc(greeting)}</p>'
        f'<p style="margin:0 0 14px;font-size:14px;line-height:1.55;color:#44403C;">{esc(intro)}</p>'
        f'{otp_html}{rows_html}{cta_html}'
        '</td></tr>'
        '<tr><td style="background:#FAF7F2;padding:14px 26px;border-top:1px solid #F5EFE6;font-size:12px;color:#78716C;">'
        f'{esc(footer_note)}'
        '</td></tr>'
        '</table></td></tr></table></body></html>'
    )


def _send_via_webhook(webhook_url, subject, message, recipients, html_message=None):
    data = {
        'to': ','.join(recipients),
        'subject': subject,
        'body': message,
    }
    if html_message:
        data['htmlBody'] = html_message
    payload = json.dumps(data).encode('utf-8')
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 400:
            raise RuntimeError(f'Email webhook returned HTTP {resp.status}')


def _send_via_brevo(api_key, subject, message, recipients, html_message=None):
    sender_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'support.peoply@gmail.com')
    body = {
        'sender': {'name': 'PEOPLY HRMS', 'email': sender_email},
        'to': [{'email': r} for r in recipients],
        'subject': subject,
        'textContent': message,
    }
    if html_message:
        body['htmlContent'] = html_message
    payload = json.dumps(body).encode('utf-8')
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


def _deliver_one(subject, message, recipients, webhook_url, brevo_key, html_message=None):
    try:
        if 'locmem' in settings.EMAIL_BACKEND:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=False,
            )
        elif webhook_url:
            _send_via_webhook(webhook_url, subject, message, recipients, html_message=html_message)
        elif brevo_key:
            _send_via_brevo(brevo_key, subject, message, recipients, html_message=html_message)
        else:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=False,
            )
    except Exception:
        logger.exception('Failed to send email (%s) to %s', subject, recipients)


def send_peoply_email(subject, message, recipient_list, html_message=None, async_send=True):
    """Send email via Google Apps Script webhook, Brevo HTTPS API, or Django SMTP."""
    send_peoply_email_batch([(subject, message, recipient_list, html_message)], async_send=async_send)


def send_peoply_email_batch(items, async_send=True):
    """Send one or more (subject, message, recipient_list[, html_message]) emails sequentially."""
    prepared = []
    for item in items:
        subject, message, recipient_list = item[0], item[1], item[2]
        html_message = item[3] if len(item) > 3 else None
        recipients = [email for email in dict.fromkeys(recipient_list) if email]
        if recipients:
            prepared.append((subject, message, recipients, html_message))
    if not prepared:
        return

    webhook_url = os.getenv('EMAIL_WEBHOOK_URL', '').strip()
    brevo_key = os.getenv('BREVO_API_KEY', '').strip()

    def _deliver_all():
        for subject, message, recipients, html_message in prepared:
            _deliver_one(subject, message, recipients, webhook_url, brevo_key, html_message=html_message)

    if not async_send or 'locmem' in settings.EMAIL_BACKEND:
        _deliver_all()
    else:
        threading.Thread(target=_deliver_all, daemon=True).start()
