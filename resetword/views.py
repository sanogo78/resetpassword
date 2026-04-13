from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .forms import EmailAuthenticationForm, SignUpForm
from .tokens import account_activation_token


User = get_user_model()


def home(request):
    return render(request, 'resetword/home.html')


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        current_site = get_current_site(request)
        subject = 'Activez votre compte'
        message = render_to_string(
            'resetword/emails/account_activation_email.txt',
            {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
                'protocol': 'https' if request.is_secure() else 'http',
            },
        )
        email = EmailMessage(subject, message, to=[user.email])
        email.send()
        messages.success(
            request,
            "Compte cree. Verifiez votre boite Gmail pour activer votre compte.",
        )
        return redirect('activation_sent')

    return render(request, 'resetword/login.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = EmailAuthenticationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        identifier = form.cleaned_data['identifier']
        password = form.cleaned_data['password']
        user = form.get_user_from_identifier(identifier)
        authenticated_user = authenticate(
            request,
            username=user.username,
            password=password,
        )
        if authenticated_user is not None:
            login(request, authenticated_user)
            messages.success(request, 'Connexion reussie.')
            return redirect('home')

        form.add_error(None, 'Connexion impossible avec ces informations.')

    return render(request, 'resetword/logout.html', {'form': form})


@login_required
def account_view(request):
    return render(request, 'resetword/account.html')


def activation_sent_view(request):
    return render(request, 'resetword/activation_sent.html')


def activate_account_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save(update_fields=['is_active'])
        messages.success(request, 'Votre compte est maintenant active. Vous pouvez vous connecter.')
        return redirect('login')

    messages.error(request, "Le lien d'activation est invalide ou a expire.")
    return render(request, 'resetword/activation_invalid.html', status=400)
