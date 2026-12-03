from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def signup_view(request):
    """Inscription d'un élève. Le compte créé n'est JAMAIS staff ni superuser :
    seul un administrateur peut faire d'un compte un « prof » (case « Statut équipe » dans /admin/)."""
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)            # l'élève est connecté tout de suite
            return redirect(settings.LOGIN_REDIRECT_URL)
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})

