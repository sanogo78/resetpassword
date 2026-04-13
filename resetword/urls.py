from django.contrib.auth import views as auth_views
from django.urls import path

from resetword import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('activation-sent/', views.activation_sent_view, name='activation_sent'),
    path('activate/<uidb64>/<token>/', views.activate_account_view, name='activate'),
    path('login/', views.login_view, name='login'),
    path('account/', views.account_view, name='account'),
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout',
    ),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='resetword/reset.html',
            email_template_name='resetword/emails/password_reset_email.txt',
            subject_template_name='resetword/emails/password_reset_subject.txt',
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='resetword/password_reset_done.html'
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='resetword/password_reset_confirm.html'
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='resetword/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),
]
