
from django.shortcuts import render


# Create your views here.
def home(request):
    return render(request, 'resetword/home.html')


def user_login(request):
    return render(request, 'resetword/login.html')


def user_logout(request):
    return render(request, 'resetword/logout.html')


def user_reset(request):
    return render(request, 'resetword/reset.html')

def logout(request):
    return render(request, 'resetword/home.html')