from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.contrib.sessions.models import Session
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import UserSession


User = get_user_model()


@receiver(user_logged_in)
def keep_single_session(sender, request, user, **kwargs):
    current_session_key = request.session.session_key
    active_session, _ = UserSession.objects.get_or_create(user=user)

    if active_session.session_key and active_session.session_key != current_session_key:
        Session.objects.filter(session_key=active_session.session_key).delete()

    active_session.session_key = current_session_key
    active_session.save(update_fields=['session_key', 'updated_at'])


@receiver(user_logged_out)
def clear_stored_session(sender, request, user, **kwargs):
    if user and user.is_authenticated:
        UserSession.objects.filter(user=user).update(session_key=None)


@receiver(post_delete, sender=User)
def delete_related_session(sender, instance, **kwargs):
    UserSession.objects.filter(user=instance).delete()
