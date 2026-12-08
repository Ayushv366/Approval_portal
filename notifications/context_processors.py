def notification_context(request):
    count = 0
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        try:
            from notifications.models import Notification
            count = Notification.objects.filter(recipient=user, is_read=False).count()
        except Exception:
            count = 0
    return {'unread_notification_count': count}
