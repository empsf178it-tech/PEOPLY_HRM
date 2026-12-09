from apps.accounts.models import AuditLog


def get_client_ip(request):
    if not request:
        return None
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def log_audit(user, action, module, description, target_id='', request=None):
    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        module=module,
        target_id=str(target_id) if target_id else '',
        description=description,
        ip_address=get_client_ip(request),
    )

