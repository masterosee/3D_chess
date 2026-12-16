import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        "Crée le compte administrateur à partir des variables ADMIN_USERNAME et "
        "ADMIN_PASSWORD. Utile sur Render gratuit, où il n'y a pas de terminal."
    )

    def handle(self, *args, **options):
        owner = os.environ.get("OWNER_USERNAME", "").strip()
        if owner:
            _User = get_user_model()
            _u = _User.objects.filter(username__iexact=owner).first()
            if _u is None:
                self.stdout.write("OWNER_USERNAME : aucun compte nomme « %s »." % owner)
            else:
                if not (_u.is_staff and _u.is_superuser):
                    _u.is_staff = _u.is_superuser = True
                    _u.save()
                self.stdout.write("Administrateur : « %s »." % _u.username)
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not username or not password:
            self.stdout.write("ADMIN_USERNAME / ADMIN_PASSWORD absents : rien à faire.")
            return
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username, defaults={"is_staff": True, "is_superuser": True}
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(f"Compte administrateur « {username} » créé.")
        else:
            # On ne touche pas au mot de passe : tu peux l'avoir changé depuis le site.
            if not (user.is_staff and user.is_superuser):
                user.is_staff = user.is_superuser = True
                user.save()
            self.stdout.write(f"Compte « {username} » déjà présent : conservé tel quel.")