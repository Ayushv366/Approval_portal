from .models import AuditLog


def log_action(actor=None, action='', target=None, details='', request=None):
    ip = None
    if request:
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR')
    target_type = ''
    target_id = ''
    if target is not None:
        target_type = target.__class__.__name__
        target_id = str(getattr(target, 'pk', ''))
    AuditLog.objects.create(
        actor=actor if getattr(actor, 'is_authenticated', False) else None,
        action=action[:150],
        target_type=target_type,
        target_id=target_id,
        details=details,
        ip_address=ip,
    )
