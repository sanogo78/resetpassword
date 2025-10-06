from django.urls import path
from resetword import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login', views.user_login, name='login'),
    path('logout', views.user_logout, name='logout'),
    path('reset', views.user_reset, name='reset'),
    path('logout', views.logout, name="logout"),
]
