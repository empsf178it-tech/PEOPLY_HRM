import logging
import threading
from django.conf import settings
from django.core.mail import send_mail

from apps.accounts.models import CompanySettings

logger = logging.getLogger(__name__)


def _get_company_context():
    cfg = CompanySettings.objects.first()
    return {
        'company_name': cfg.company_name if cfg else 'PEOPLY Enterprise',
        'hr_email': cfg.email if cfg and cfg.email else None,
    }


def _safe_send(subject, message, recipient_list):
    recipients = [email for email in dict.fromkeys(recipient_list) if email]
    if not recipients:
        return

    def _deliver():
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )
        except Exception:
            logger.exception('Failed to send employee notification email (%s) to %s', subject, recipients)

    if 'locmem' in settings.EMAIL_BACKEND:
        _deliver()
    else:
        threading.Thread(target=_deliver, daemon=True).start()


def send_employee_welcome_email(employee, initial_password=None):
    """Send welcome email to newly added employee and notify HR / reporting manager."""
    ctx = _get_company_context()
    company = ctx['company_name']
    dept = employee.department.name if employee.department else '—'
    desig = employee.designation.title if employee.designation else '—'

    cred_block = (
        f"\nLogin Email: {employee.email}\nTemporary Password: {initial_password}\n"
        if initial_password and employee.user_id
        else ''
    )

    _safe_send(
        subject=f"Welcome to {company} — {employee.employee_id}",
        message=(
            f"Hi {employee.full_name},\n\n"
            f"Welcome to {company}! Your employee profile has been created.\n\n"
            f"Employee ID: {employee.employee_id}\n"
            f"Department: {dept}\n"
            f"Designation: {desig}\n"
            f"Joining Date: {employee.joining_date}\n"
            f"{cred_block}\n"
            f"Please sign in and change your password on first login.\n\n"
            f"Regards,\n{company} HR Team"
        ),
        recipient_list=[employee.email],
    )

    staff_recipients = [ctx['hr_email']]
    if employee.reporting_manager and employee.reporting_manager.email:
        staff_recipients.append(employee.reporting_manager.email)

    _safe_send(
        subject=f"[{company}] New Employee Added: {employee.full_name} ({employee.employee_id})",
        message=(
            f"A new employee has been added to {company}.\n\n"
            f"Name: {employee.full_name}\n"
            f"Employee ID: {employee.employee_id}\n"
            f"Email: {employee.email}\n"
            f"Department: {dept}\n"
            f"Designation: {desig}\n"
            f"Joining Date: {employee.joining_date}\n"
        ),
        recipient_list=staff_recipients,
    )


def send_employee_offboarding_email(employee):
    """Send resignation/offboarding confirmation to employee and notify HR / reporting manager."""
    ctx = _get_company_context()
    company = ctx['company_name']
    dept = employee.department.name if employee.department else '—'
    reason = employee.offboarding_reason or 'Not specified'

    _safe_send(
        subject=f"[{company}] Resignation / Offboarding Update — {employee.employee_id}",
        message=(
            f"Hi {employee.full_name},\n\n"
            f"This is to confirm that your resignation/offboarding has been processed.\n\n"
            f"Employee ID: {employee.employee_id}\n"
            f"Department: {dept}\n"
            f"Last Working / Offboarding Date: {employee.offboarding_date}\n"
            f"Reason: {reason}\n\n"
            f"If you have any questions, please reach out to HR.\n\n"
            f"Regards,\n{company} HR Team"
        ),
        recipient_list=[employee.email],
    )

    staff_recipients = [ctx['hr_email']]
    if employee.reporting_manager and employee.reporting_manager.email:
        staff_recipients.append(employee.reporting_manager.email)

    _safe_send(
        subject=f"[{company}] Employee Resignation / Offboarded: {employee.full_name} ({employee.employee_id})",
        message=(
            f"Employee resignation/offboarding has been recorded.\n\n"
            f"Name: {employee.full_name}\n"
            f"Employee ID: {employee.employee_id}\n"
            f"Department: {dept}\n"
            f"Offboarding Date: {employee.offboarding_date}\n"
            f"Reason: {reason}\n"
        ),
        recipient_list=staff_recipients,
    )
