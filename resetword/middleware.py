from django.contrib import messages
from django.contrib.auth import logout

from .models import UserSession


class SingleSessionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            current_session_key = request.session.session_key
            active_session = UserSession.objects.filter(user=request.user).first()

            if active_session and active_session.session_key:
                if current_session_key != active_session.session_key:
                    logout(request)
                    messages.warning(
                        request,
                        'Votre session a ete fermee car votre compte a ete ouvert ailleurs.',
                    )

        return self.get_response(request)
