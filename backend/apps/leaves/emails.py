from apps.accounts.mailer import send_peoply_email_batch
from apps.accounts.models import CompanySettings


def _get_company_context():
    cfg = CompanySettings.objects.first()
    return {
        'company_name': cfg.company_name if cfg else 'PEOPLY Enterprise',
        'hr_email': cfg.email if cfg and cfg.email else None,
    }


def _safe_send(subject, message, recipient_list):
    send_peoply_email(subject, message, recipient_list)


def send_leave_applied_email(leave_req):
    """Notify manager/HR and confirm to employee when a leave request is submitted."""
    ctx = _get_company_context()
    company = ctx['company_name']
    emp = leave_req.employee
    reason = leave_req.reason or 'Not specified'

    approvers = []
    if emp.reporting_manager and emp.reporting_manager.email:
        approvers.append(emp.reporting_manager.email)
    if ctx['hr_email']:
        approvers.append(ctx['hr_email'])

    send_peoply_email_batch([
        (
            f"[{company}] Leave Request Submitted — {leave_req.leave_type.name}",
            (
                f"Hi {emp.full_name},\n\n"
                f"Your leave request has been submitted.\n\n"
                f"Leave Type: {leave_req.leave_type.name}\n"
                f"Dates: {leave_req.start_date} to {leave_req.end_date} ({leave_req.total_days} day(s))\n"
                f"Status: {leave_req.status}\n"
                f"Reason: {reason}\n\n"
                f"Regards,\n{company} HR Team"
            ),
            [emp.email],
        ),
        (
            f"[{company}] New Leave Request: {emp.full_name} ({emp.employee_id})",
            (
                f"{emp.full_name} ({emp.employee_id}) has applied for leave.\n\n"
                f"Leave Type: {leave_req.leave_type.name}\n"
                f"Dates: {leave_req.start_date} to {leave_req.end_date} ({leave_req.total_days} day(s))\n"
                f"Reason: {reason}\n"
                f"Current Status: {leave_req.status}\n"
            ),
            approvers,
        ),
    ])


def send_leave_status_email(leave_req, status_label, remarks=''):
    """Notify employee (and HR when forwarded) when a leave request is approved or rejected."""
    ctx = _get_company_context()
    company = ctx['company_name']
    emp = leave_req.employee
    remarks_line = f"Remarks: {remarks}\n" if remarks else ''

    items = [
        (
            f"[{company}] Leave Request {status_label} — {leave_req.leave_type.name}",
            (
                f"Hi {emp.full_name},\n\n"
                f"Your leave request has been {status_label.lower()}.\n\n"
                f"Leave Type: {leave_req.leave_type.name}\n"
                f"Dates: {leave_req.start_date} to {leave_req.end_date} ({leave_req.total_days} day(s))\n"
                f"Current Status: {leave_req.status}\n"
                f"{remarks_line}\n"
                f"Regards,\n{company} HR Team"
            ),
            [emp.email],
        )
    ]

    if leave_req.status == 'PENDING_HR' and ctx['hr_email']:
        items.append((
            f"[{company}] Leave Pending HR Final Approval: {emp.full_name}",
            (
                f"Manager approved {emp.full_name}'s leave request; it is now pending HR final approval.\n\n"
                f"Leave Type: {leave_req.leave_type.name}\n"
                f"Dates: {leave_req.start_date} to {leave_req.end_date} ({leave_req.total_days} day(s))\n"
            ),
            [ctx['hr_email']],
        ))

    send_peoply_email_batch(items)
