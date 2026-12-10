from apps.accounts.mailer import build_premium_email_html, send_peoply_email_batch
from apps.accounts.models import CompanySettings


def _get_company_context():
    cfg = CompanySettings.objects.first()
    return {
        'company_name': cfg.company_name if cfg else 'PEOPLY Enterprise',
        'hr_email': cfg.email if cfg and cfg.email else None,
    }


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

    emp_details = [
        ('Employee ID', employee.employee_id),
        ('Department', dept),
        ('Designation', desig),
        ('Joining Date', str(employee.joining_date)),
    ]
    if initial_password and employee.user_id:
        emp_details.extend([
            ('Login Email', employee.email),
            ('Temporary Password', initial_password),
        ])

    emp_html = build_premium_email_html(
        title=f'Welcome to {company}',
        greeting=f'Hi {employee.full_name},',
        intro=f'Your employee profile on {company} has been created. Please sign in and update your password on first login.',
        details=emp_details,
        cta_label='Sign In to PEOPLY',
        footer_note=f'Sent by {company} HR Team',
    )

    staff_recipients = [ctx['hr_email']]
    if employee.reporting_manager and employee.reporting_manager.email:
        staff_recipients.append(employee.reporting_manager.email)

    staff_html = build_premium_email_html(
        title=f'New Employee Added — {employee.full_name}',
        greeting='Hello Team,',
        intro=f'A new employee profile has been added to {company}.',
        details=[
            ('Name', employee.full_name),
            ('Employee ID', employee.employee_id),
            ('Work Email', employee.email),
            ('Department', dept),
            ('Designation', desig),
            ('Joining Date', str(employee.joining_date)),
        ],
        cta_label='View Employee Directory',
        footer_note=f'{company} HR Notification',
    )

    send_peoply_email_batch([
        (
            f"Welcome to {company} — {employee.employee_id}",
            (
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
            [employee.email],
            emp_html,
        ),
        (
            f"[{company}] New Employee Added: {employee.full_name} ({employee.employee_id})",
            (
                f"A new employee has been added to {company}.\n\n"
                f"Name: {employee.full_name}\n"
                f"Employee ID: {employee.employee_id}\n"
                f"Email: {employee.email}\n"
                f"Department: {dept}\n"
                f"Designation: {desig}\n"
                f"Joining Date: {employee.joining_date}\n"
            ),
            staff_recipients,
            staff_html,
        ),
    ])


def send_employee_offboarding_email(employee):
    """Send resignation/offboarding confirmation to employee and notify HR / reporting manager."""
    ctx = _get_company_context()
    company = ctx['company_name']
    dept = employee.department.name if employee.department else '—'
    reason = employee.offboarding_reason or 'Not specified'

    emp_html = build_premium_email_html(
        title='Resignation / Offboarding Confirmation',
        greeting=f'Hi {employee.full_name},',
        intro='This is to confirm that your resignation/offboarding has been processed in PEOPLY.',
        details=[
            ('Employee ID', employee.employee_id),
            ('Department', dept),
            ('Offboarding Date', str(employee.offboarding_date)),
            ('Reason', reason),
        ],
        cta_label=None,
        cta_url=None,
        footer_note=f'If you have any questions, please reach out to {company} HR.',
    )

    staff_recipients = [ctx['hr_email']]
    if employee.reporting_manager and employee.reporting_manager.email:
        staff_recipients.append(employee.reporting_manager.email)

    staff_html = build_premium_email_html(
        title=f'Employee Offboarded — {employee.full_name}',
        greeting='Hello Team,',
        intro='An employee resignation/offboarding has been recorded.',
        details=[
            ('Name', employee.full_name),
            ('Employee ID', employee.employee_id),
            ('Department', dept),
            ('Offboarding Date', str(employee.offboarding_date)),
            ('Reason', reason),
        ],
        cta_label='Open PEOPLY Portal',
        footer_note=f'{company} HR Notification',
    )

    send_peoply_email_batch([
        (
            f"[{company}] Resignation / Offboarding Update — {employee.employee_id}",
            (
                f"Hi {employee.full_name},\n\n"
                f"This is to confirm that your resignation/offboarding has been processed.\n\n"
                f"Employee ID: {employee.employee_id}\n"
                f"Department: {dept}\n"
                f"Last Working / Offboarding Date: {employee.offboarding_date}\n"
                f"Reason: {reason}\n\n"
                f"If you have any questions, please reach out to HR.\n\n"
                f"Regards,\n{company} HR Team"
            ),
            [employee.email],
            emp_html,
        ),
        (
            f"[{company}] Employee Resignation / Offboarded: {employee.full_name} ({employee.employee_id})",
            (
                f"Employee resignation/offboarding has been recorded.\n\n"
                f"Name: {employee.full_name}\n"
                f"Employee ID: {employee.employee_id}\n"
                f"Department: {dept}\n"
                f"Offboarding Date: {employee.offboarding_date}\n"
                f"Reason: {reason}\n"
            ),
            staff_recipients,
            staff_html,
        ),
    ])
