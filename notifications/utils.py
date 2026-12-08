from django.core.mail import send_mail
from django.conf import settings
from .models import Notification


def notify(recipient, title, message, ntype='info', link=''):
    if not recipient:
        return None
    return Notification.objects.create(recipient=recipient, title=title, message=message, type=ntype, link=link)


def send_notification_email(recipient, subject, message):
    email = getattr(recipient, 'email', '')
    if not email:
        return
    try:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)
    except Exception:
        pass
